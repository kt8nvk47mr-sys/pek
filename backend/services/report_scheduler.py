"""Report scheduler — automated email digests and reports."""
import os
from datetime import datetime

try:
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.cron import CronTrigger
    HAS_SCHEDULER = True
except ImportError:
    HAS_SCHEDULER = False

scheduler = None


def daily_digest():
    """Send daily digest email."""
    from backend.services.alerter_engine import check_alerts
    from backend.integrations.email_service import send_alert_email

    alerts = check_alerts()
    if not alerts:
        return

    body = "<h1>GenBI Daily Digest</h1><ul>"
    for alert in alerts:
        body += f"<li><b>{alert['severity'].upper()}</b>: {alert['message']} ({alert['count']})</li>"
    body += f"</ul><p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>"

    to = os.getenv("ALERT_EMAIL", "admin@example.com")
    send_alert_email(to, f"GenBI Daily Digest — {datetime.now().strftime('%Y-%m-%d')}", body)


def weekly_review():
    """Send weekly review email."""
    from backend.integrations.email_service import send_alert_email

    body = "<h1>GenBI Weekly Review</h1><p>Weekly summary of procurement activity.</p>"
    to = os.getenv("ALERT_EMAIL", "admin@example.com")
    send_alert_email(to, f"GenBI Weekly Review — {datetime.now().strftime('%Y-%m-%d')}", body)


def quarterly_report():
    """Send quarterly report email."""
    from backend.integrations.email_service import send_alert_email

    body = "<h1>GenBI Quarterly Report</h1><p>Quarterly procurement analysis.</p>"
    to = os.getenv("ALERT_EMAIL", "admin@example.com")
    send_alert_email(to, f"GenBI Quarterly Report — Q{(datetime.now().month - 1) // 3 + 1}", body)


def start_scheduler():
    global scheduler
    if not HAS_SCHEDULER:
        print("APScheduler not installed — scheduler disabled")
        return

    scheduler = BackgroundScheduler()

    # Daily digest at 8:00
    scheduler.add_job(daily_digest, CronTrigger(hour=8, minute=0), id='daily_digest')

    # Weekly review on Monday at 9:00
    scheduler.add_job(weekly_review, CronTrigger(day_of_week='mon', hour=9, minute=0), id='weekly_review')

    # Quarterly report on 1st of quarter month at 10:00
    scheduler.add_job(quarterly_report, CronTrigger(month='1,4,7,10', day=1, hour=10, minute=0), id='quarterly_report')

    scheduler.start()
    print("Report scheduler started")


def stop_scheduler():
    global scheduler
    if scheduler:
        scheduler.shutdown()
