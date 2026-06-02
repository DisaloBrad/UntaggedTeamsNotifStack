import os 
import json
import urllib3
from common.utils import check_keys_exist

def check_tags(Tags, service, resourceName, awsRegion, awsAccount, UserEmail):
    webhook_url = os.environ["MSTeamsWebhookURL"]

    if check_keys_exist(Tags):
        print("All required tags are present.")
        return

    print("Missing required tags. Sending message to Teams.")

    adaptive_card_payload = {
        "type": "message",
        "attachments": [
            {
                "contentType": "application/vnd.microsoft.card.adaptive",
                "content": {
                    "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                    "type": "AdaptiveCard",
                    "version": "1.6",
                    "body": [
                        {
                            "type": "TextBlock",
                            "size": "Medium",
                            "weight": "Bolder",
                            "text": f"Missing Tags on {service}"
                        },
                        {
                            "type": "TextBlock",
                            "text": f"A resource named **{resourceName}** was created in **{service}** in region **{awsRegion}** (Account: {awsAccount}) by <at>{UserEmail}</at>.",
                            "wrap": True
                        },
                        {
                            "type": "TextBlock",
                            "text": "As part of our governance protocol for AWS accounts, we kindly request that you tag your resources according to the mandatory tags defined below.",
                            "wrap": True
                        },
                        {
                            "type": "TextBlock",
                            "text": "If provisioning was conducted through Infrastructure as Code (IaC), please ensure that these tags are added to all associated resources. **Important:** If no action is taken to tag the resource appropriately, it will be considered unneeded and will be scheduled for deletion.",
                            "wrap": True
                        }
                    ],
                    "actions": [
                        {
                            "type": "Action.OpenUrl",
                            "title": "View Tagging Guidelines",
                            "url": "https://confluence.collaboration-man.com/display/MTBDANDA/E-Spoke+RIO+AWS+Accounts+Tagging#ESpokeRIOAWSAccountsTagging-TaggingSchema"
                        }
                    ],
                    "msteams": {
                        "entities": [
                            {
                                "type": "mention",
                                "text": f"<at>{UserEmail}</at>",
                                "mentioned": {
                                    "id": f"{UserEmail}",
                                    "name": f"{UserEmail}"
                                    }
                            }
                        ]
                    }
                }
            }
        ]
    }

    try:
        http = urllib3.PoolManager()
        r = http.request(
            "POST",
            webhook_url,
            body=json.dumps(adaptive_card_payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            timeout=60
        )

        if r.status == 200:
            print("Message sent successfully")
            return True
        else:
            raise Exception(f"Failed to send message to Teams. Status code: {r.status}")
    

    except Exception as e:
        print("Error sending message to Teams:", str(e))