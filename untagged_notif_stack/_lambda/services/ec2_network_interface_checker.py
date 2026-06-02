import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions


def handle_network_interface_event(event, awsRegion, awsAccount, principalId):
    eni_id = event['resourceDetails']['detail']['responseElements']['networkInterface']['networkInterfaceId']

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    ec2 = boto3.client('ec2', region_name=awsRegion)
    try:
        response = ec2.describe_network_interfaces(NetworkInterfaceIds=[eni_id])
        tag_set = response['NetworkInterfaces'][0].get('TagSet', [])
        print('tag_set',tag_set)
    except botocore.exceptions.ClientError:
        tag_set = []

    check_tags(
        tag_set, 'Network Interface', eni_id,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"
