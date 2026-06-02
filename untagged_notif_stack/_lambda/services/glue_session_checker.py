import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_glue_session_event(event, awsRegion, awsAccount, principalId):
    session_id = event['resourceDetails']['detail']['responseElements']['session']['Id']
    session_arn = f'arn:aws:glue:{awsRegion}:{awsAccount}:session/{session_id}'

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    glue = boto3.client('glue', region_name=awsRegion)
    try:
        response = glue.get_tags(ResourceArn=session_arn)
        tag_dict = response.get('Tags', {})
        tag_set = [{'Key': k, 'Value': v} for k, v in tag_dict.items()]
        print('tag_set',tag_set)
    except botocore.exceptions.ClientError:
        tag_set = []

    check_tags(
        tag_set, 'a Glue interactive session', session_id,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"