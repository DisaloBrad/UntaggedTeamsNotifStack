import boto3
from common.check_tags import check_tags
from common.utils import extract_email
import botocore.exceptions



    

def handle_ec2_event(event, awsRegion, awsAccount, principalId):
    instanceId = event['resourceDetails']['detail']["responseElements"]["instancesSet"]["items"][0]["instanceId"]
    
    UserEmail = extract_email(principalId, event)
    print('User/Creator:', UserEmail)
    
    if not UserEmail:
        return "it is neither an user nor a stack"
    
    ec2 = boto3.client('ec2', region_name=awsRegion)
    try:
        response = ec2.describe_instances(InstanceIds=[instanceId])
        reservations = response.get('Reservations', [])
        
        if not reservations or not reservations[0].get('Instances'):
            print(f"EC2 instance {instanceId} not found.")
            return "instance does not exist"
        
        ec2_instance = reservations[0]['Instances'][0]
        tag_set = ec2_instance.get('Tags', [])
        print('tag_set',tag_set)


    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'InvalidInstanceID.NotFound':
            print(f"EC2 instance {instanceId} does not exist.")
            return "instance does not exist"
        elif error_code == 'UnauthorizedOperation' or error_code == 'AccessDenied':
            print(f"Access denied for EC2 instance {instanceId}.")
            return "access denied"
        elif error_code == 'InvalidInstanceID.Malformed':
            print(f"EC2 instance {instanceId} does not exist.")
            return "instance does not exist"
        else:
            raise
    
    check_tags(tag_set, 'EC2 Instance', instanceId, 
                awsRegion, awsAccount, UserEmail)
    return "handled"


