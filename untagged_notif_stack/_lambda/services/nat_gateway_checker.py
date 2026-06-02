import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions


def handle_nat_gateway_event(event, awsRegion, awsAccount, principalId):
    nat_id = event['resourceDetails']['detail']['responseElements']['CreateNatGatewayResponse']['natGateway']['natGatewayId']
    nat_arn = f"arn:aws:ec2:{awsRegion}:{awsAccount}:natgateway/{nat_id}"

    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    ec2 = boto3.client('ec2', region_name=awsRegion)
    try:
        response = ec2.describe_nat_gateways(NatGatewayIds=[nat_id])
        tag_set = response['NatGateways'][0].get('Tags', [])
        print('tag_set',tag_set)
    
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NatGatewayMalformed':
            print(f"Natgateway {nat_id} does not exist.")
            return "Natgateway does not exist"
        elif error_code == 'AccessDeniedException':
            print(f"Access denied for Natgateway {nat_id}.")
            return "access denied"
        else:
            raise

    check_tags(
        tag_set, 'NAT Gateway', nat_id,
        awsRegion, awsAccount, UserEmail
    )
    return "handled"

