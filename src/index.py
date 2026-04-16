import boto3
import json
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime


def lambda_handler(event, context):
    region = os.environ.get('REGION', 'eu-west-1')
    dashboard_name = os.environ.get('DASHBOARD_NAME', 'main')
    sender = os.environ.get('SENDER_EMAIL')
    recipients = [r.strip() for r in os.environ.get('RECIPIENT_EMAILS', '').split(',') if r.strip()]

    cloudwatch = boto3.client('cloudwatch', region_name=region)
    ses = boto3.client('ses', region_name=region)

    response = cloudwatch.get_dashboard(DashboardName=dashboard_name)
    dashboard_body = json.loads(response['DashboardBody'])
    dashboard_start = dashboard_body.get('start', '-PT24H')

    metric_widgets = [
        (i, w) for i, w in enumerate(dashboard_body.get('widgets', []))
        if w.get('type') == 'metric'
    ]
    metric_widgets.sort(key=lambda x: x[1]['properties'].get('title', f'Widget {x[0]}').lower())

    images = []
    for i, widget in metric_widgets:
        props = widget['properties']
        widget_def = {
            'metrics': props.get('metrics', []),
            'view': props.get('view', 'timeSeries'),
            'stacked': props.get('stacked', False),
            'region': props.get('region', region),
            'period': props.get('period', 300),
            'title': props.get('title', f'Widget {i}'),
            'stat': props.get('stat', 'Average'),
            'start': dashboard_start,
            'width': 800,
            'height': 350,
        }

        img_response = cloudwatch.get_metric_widget_image(
            MetricWidget=json.dumps(widget_def)
        )
        images.append({
            'title': props.get('title', f'Widget {i}'),
            'data': img_response['MetricWidgetImage'],
            'cid': f'widget_{i}',
        })

    subject_prefix = os.environ.get('EMAIL_SUBJECT_PREFIX', 'CloudWatch Dashboard')
    today = datetime.utcnow().strftime('%Y-%m-%d')
    subject = f'{subject_prefix}: {dashboard_name} - {today}'

    html_parts = [f'<h2>{subject_prefix}: {dashboard_name}</h2><p>{today} UTC</p>']
    for img in images:
        html_parts.append(f'<h3>{img["title"]}</h3>')
        html_parts.append(f'<img src="cid:{img["cid"]}" style="max-width:100%;border:1px solid #ddd;"><br><br>')
    html_body = '<html><body style="font-family:sans-serif;">' + ''.join(html_parts) + '</body></html>'

    msg = MIMEMultipart('related')
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = ', '.join(recipients)

    alt = MIMEMultipart('alternative')
    msg.attach(alt)
    alt.attach(MIMEText(html_body, 'html'))

    for img in images:
        mime_img = MIMEImage(img['data'], 'png')
        mime_img.add_header('Content-ID', f'<{img["cid"]}>')
        mime_img.add_header('Content-Disposition', 'inline', filename=f'{img["cid"]}.png')
        msg.attach(mime_img)

    ses.send_raw_email(
        Source=sender,
        Destinations=recipients,
        RawMessage={'Data': msg.as_string()},
    )

    print(f"Dashboard email sent: {subject} -> {recipients}")
    return {'statusCode': 200, 'body': 'Email sent'}
