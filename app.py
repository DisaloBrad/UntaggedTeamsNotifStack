#!/usr/bin/env python3
import os

import aws_cdk as cdk

from untagged_notif_stack.untagged_notif_stack_stack import UntaggedNotifStackStack

account_to_deploy = '111111111111'
region_to_deploy = 'eu-west-1'

app = cdk.App()
UntaggedNotifStackStack(app, "UntaggedNotifStackStack",
    env=cdk.Environment(account=account_to_deploy, region=region_to_deploy)
    )

app.synth()