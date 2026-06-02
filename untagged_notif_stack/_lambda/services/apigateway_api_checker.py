import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions





def handle_apigateway_event(event, awsRegion, awsAccount, principalId):
    eventName = event['resourceDetails']['detail']['eventName']
    
    if event['resourceDetails']['detail']['eventSource'] == "apigateway.amazonaws.com" and eventName == "CreateRestApi":
        api_id = event['resourceDetails']['detail']['responseElements']['id']
        api_name = event['resourceDetails']['detail']['responseElements'].get('name', 'Unnamed REST API')
        api_arn = f"arn:aws:apigateway:{awsRegion}::/restapis/{api_id}"
        client = boto3.client('apigateway', region_name=awsRegion)
        get_tags = lambda arn: client.get_tags(resourceArn=arn).get('tags', {})
        resource_type = "API Gateway REST API"

    elif event['resourceDetails']['detail']['eventSource'] == "apigatewayv2.amazonaws.com" and eventName == "CreateApi":
        api_id = event['resourceDetails']['detail']['responseElements']['apiId']
        api_name = event['resourceDetails']['detail']['responseElements'].get('name', 'Unnamed HTTP/WebSocket API')
        api_arn = f"arn:aws:apigateway:{awsRegion}::/apis/{api_id}"
        client = boto3.client('apigatewayv2', region_name=awsRegion)
        get_tags = lambda arn: client.get_tags(ResourceArn=arn).get('Tags', {})
        resource_type = "API Gateway HTTP/WebSocket API"
    
    else:
        return "unsupported API Gateway event"

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"

    try:
        tag_dict = get_tags(api_arn)
        tag_set = [{'Key': k, 'Value': v} for k, v in tag_dict.items()] if tag_dict else []
        print('tag_set',tag_set)
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NotFoundException':
            print(f"API Gateway {api_id} does not exist.")
            return "API Gateway does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for API Gateway {api_id}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, resource_type, api_name,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"

