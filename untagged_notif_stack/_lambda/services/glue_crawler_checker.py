import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_glue_crawler_event(event, awsRegion, awsAccount, principalId):
    crawler_name = event['resourceDetails']['detail']['requestParameters']['name']
    crawler_arn = f'arn:aws:glue:{awsRegion}:{awsAccount}:crawler/{crawler_name}'

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    glue = boto3.client('glue', region_name=awsRegion)
    try:
        glue.get_crawler(Name=crawler_name)

        response = glue.get_tags(ResourceArn=crawler_arn)
        tag_set = [{'Key': k, 'Value': v} for k, v in response.get('Tags', {}).items()]
        print('tag_set',tag_set)


    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'EntityNotFoundException':
            print(f"Glue crawler {crawler_name} does not exist.")
            return "crawler does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for Glue crawler {crawler_name}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, 'Glue crawler', crawler_name,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
