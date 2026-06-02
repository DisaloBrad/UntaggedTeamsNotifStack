import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_waf_event(event, awsRegion, awsAccount, principalId):
    acl_name = event['resourceDetails']['detail']['requestParameters']['name']
    scope = event['resourceDetails']['detail']['requestParameters']['scope']
    acl_arn = event['resourceDetails']['detail']['responseElements']['summary']['ARN']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    waf = boto3.client('wafv2', region_name=awsRegion)
    try:
        response = waf.list_tags_for_resource(ResourceARN=acl_arn)
        tag_set = response.get('TagInfoForResource', {}).get('TagList', [])
        print('tag_set',tag_set)
    
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'WAFNonexistentItemException':
            print(f"WAF ACL {acl_name} does not exist.")
            return "WAF ACL does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for WAF ACL {acl_name}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, f'WAF ACL ({scope})', acl_name,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"

