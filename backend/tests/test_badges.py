"""Tests for BadgeService — badge checking and retrieval."""
import pytest

from services.badges import check_badges, get_user_badges, BADGE_DEFINITIONS

USER_ID = 1


def _add_session(conn, score, opponent_id=1):
    conn.execute(
        "INSERT INTO simulation_sessions (user_id, opponent_id, scenario, score) VALUES (?, ?, ?, ?)",
        (USER_ID, opponent_id, "test", score),
    )
    conn.commit()


class TestCheckBadges:
    def test_first_training(self, badge_db):
        _add_session(badge_db, 5)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "first_training" in types

    def test_first_win(self, badge_db):
        _add_session(badge_db, 7)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "first_win" in types

    def test_first_win_not_triggered_below_7(self, badge_db):
        _add_session(badge_db, 6)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "first_win" not in types

    def test_score_10(self, badge_db):
        _add_session(badge_db, 10)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "score_10" in types

    def test_avg_8_plus(self, badge_db):
        for score in [8, 8, 9, 8, 8]:
            _add_session(badge_db, score)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "avg_8_plus" in types

    def test_avg_8_plus_insufficient_sessions(self, badge_db):
        for score in [9, 9, 9, 9]:
            _add_session(badge_db, score)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "avg_8_plus" not in types

    def test_all_opponents(self, badge_db):
        for opp_id in [1, 2, 3]:
            _add_session(badge_db, 7, opponent_id=opp_id)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "all_opponents" in types

    def test_trainings_10(self, badge_db):
        for _ in range(10):
            _add_session(badge_db, 5)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "trainings_10" in types

    def test_trainings_50(self, badge_db):
        for _ in range(50):
            _add_session(badge_db, 5)
        new = check_badges(USER_ID)
        types = [b["achievement_type"] for b in new]
        assert "trainings_50" in types

    def test_no_duplicates(self, badge_db):
        _add_session(badge_db, 7)
        check_badges(USER_ID)
        new2 = check_badges(USER_ID)
        assert new2 == []


class TestGetUserBadges:
    def test_returns_all_7(self, badge_db):
        badges = get_user_badges(USER_ID)
        assert len(badges) == 7

    def test_all_locked_initially(self, badge_db):
        badges = get_user_badges(USER_ID)
        for b in badges:
            assert b["unlocked"] is False
            assert b["unlocked_at"] is None

    def test_unlocked_after_earn(self, badge_db):
        _add_session(badge_db, 10)
        check_badges(USER_ID)
        badges = get_user_badges(USER_ID)
        unlocked = {b["achievement_type"]: b for b in badges if b["unlocked"]}
        assert "first_training" in unlocked
        assert "first_win" in unlocked
        assert "score_10" in unlocked
        assert unlocked["first_training"]["unlocked_at"] is not None

    def test_badge_definitions_count(self):
        assert len(BADGE_DEFINITIONS) == 7
