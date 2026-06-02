import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_cloudwatch_loggroup_event(event, awsRegion, awsAccount, principalId):
    log_group_name = event['resourceDetails']['detail']['requestParameters']['logGroupName']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    logs = boto3.client('logs', region_name=awsRegion)
    try:
        response = logs.list_tags_log_group(logGroupName=log_group_name)
        tag_dict = response.get('tags', {})
        tag_set = [{'Key': k, 'Value': v} for k, v in tag_dict.items()]
        print('tag_set',tag_set)
    except botocore.exceptions.ClientError:
        tag_set = []

    check_tags(
        tag_set, 'a CloudWatch log group', log_group_name,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"

