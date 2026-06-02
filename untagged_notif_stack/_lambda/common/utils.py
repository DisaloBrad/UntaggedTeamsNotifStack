import re
import boto3
import datetime
import json


def check_keys_exist(data):
    # keys = {item.get('Key', item.get('key')) for item in data}
    keys = {item.get('Key') or item.get('key') or item.get('TagKey') for item in data}
    required_keys = {'assignee', 'use_case', 'application_name', 'application_type', 'iac_repository'}
    return required_keys.issubset(keys)


# This is to find stack name based on the event
# When a resource is created via stack, the cloudformation stack name will b added to the tag of the resource
def stack_finder(event):
    # Step 0: Normalize event to always work on the "detail" if it's there
    if "resourceDetails" in event:
        event = event["resourceDetails"]
    detail = event.get("detail", event)  # fallback to event itself if "detail" is missing

    # Step 1: Try to extract from tags
    request_parameters = detail.get("requestParameters", {})
    tags = request_parameters.get("tags", [])

    stack_name = next(
        (tag["value"] for tag in tags if tag.get("key") == "aws:cloudformation:stack-name"),
        None
    )

    # Step 2: Fallback: Try parsing from resource ARN
    if not stack_name:
        print('Stack name was not found in tags')
        resources = detail.get("resources", [])
        for resource in resources:
            arn = resource.get("ARN", "")
            if arn:
                resource_name = arn.split("/")[-1]
                match = re.match(r"([^-]+)-", resource_name)
                if match:
                    stack_name = match.group(1)
                    break

    if not stack_name:
        raise ValueError("CloudFormation stack name could not be found in tags or resource ARN")

    print('StackName:', stack_name)
    return stack_name



# If the principalId is a user then it return the user email.
# If the principalId is cloudformation, there's posibility that the resource is created via CreateChangeSet api or CreateStack api
def extract_email(principalId, event):
    # Split by colon and get the part after it
    parts = principalId.split(':', 1)
    if len(parts) != 2:
        return None
    value = parts[1]
 
    # Check if it's an email
    pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
    if re.match(pattern, value):
        # This means the resource is created via console
        print('it is created via user through console')
        return value
    elif value == "AWSCloudFormation":
        print('it is created via cloudformation stack')
        # Let's find the stack name based on the event
        StackName = stack_finder(event)
        # Let's find who creates the stack
        user = find_stack_creator(StackName, start_time=None, end_time=None)
        return user
    else:
        return None


# This is to find the user or user eamil based on cloudformation stack name.
# If the resource is created via cloudformation (cdk) stack, we want to know who did those api calls
def find_stack_creator(stack_name, start_time=None, end_time=None):
    cloudtrail = boto3.client('cloudtrail')

    if not start_time:
        start_time = datetime.datetime.utcnow() - datetime.timedelta(days=4)
    if not end_time:
        end_time = datetime.datetime.utcnow()

    def search_event(event_name):
        paginator = cloudtrail.get_paginator('lookup_events')
        page_iterator = paginator.paginate(
            LookupAttributes=[{'AttributeKey': 'EventName', 'AttributeValue': event_name}],
            StartTime=start_time,
            EndTime=end_time
        )

        for page in page_iterator:
            for event in page['Events']:
                try:
                    trail_event = json.loads(event['CloudTrailEvent'])
                    request_params = trail_event.get('requestParameters') or {}
                    if request_params.get('stackName') == stack_name:
                        return {
                            'event_name': event_name,
                            'stack_name': stack_name,
                            'username': event.get('Username'),
                            'event_time': event.get('EventTime'),
                            'event_details': trail_event
                        }
                except Exception as e:
                    print(f"Error parsing event: {e}")
        return None

    # First look for CreateChangeSet
    result = search_event('CreateChangeSet')
    if result:
        print('The resource is created via CreateChangeSet API call')
        return result["username"]

    # If not found, look for CreateStack
    result = search_event('The resource is created via CreateStack API call')
    if result:
        print('CreateStack')
        return result["username"]

    return False
