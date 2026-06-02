# How User extraction works in this solution

## **Overview**

This solution is designed to trace **who** created a resource in AWS by analyzing **CloudTrail events**. In cases where a resource is created via the AWS Console, identifying the creator is straightforward. However, if the resource is created by automation tools like **CloudFormation** or **CDK**, additional tracing logic is required to determine the actual user or automation agent behind the creation.
---

## **Workflow Description**

### **Step 1: Event Routing**

The entry point is a routing function that receives an AWS CloudTrail event and calls a specific handler function based on the AWS service:

* `handleS3Events()`
* `handleAppRunnerEvents()`
* `handleEC2InstanceEvents()`
* `... `

Each handler is service-specific and routes the event accordingly.

---

### **Step 2: Extracting the User Identity**

Each handler begins by calling:

```python
extract_email(principal_id, event)
```

**Inputs:**

* `principal_id`: Extracted from the CloudTrail event.
* `event`: The full CloudTrail event JSON.

**Logic:**

* If `principal_id` includes a direct **username** or **email address**, return it.
* If `principal_id` contains references to **AWS CloudFormation**, call:

---

### **Step 3: Finding the Stack Name**

```python
stack_finder(event)
```

**Purpose:**
When a resource is created by a CloudFormation stack, the stack name is usually attached as a **tag** in the CloudTrail event.

**Logic:**

* Parse the event to find resource tags.
* Extract the **stack name** from these tags (if available).

---

### **Step 4: Identifying the Stack Creator**

```python
find_stack_creator(stack_name)
```

**Purpose:**
Determine who created the CloudFormation stack using recent CloudTrail logs (last 4 days).

**Logic:**

* Search for a **`CreateChangeSet`** API call that includes the `stack_name`.

  * If found, return the username or session name (e.g., `AWS-CDK-xyz`).
* If not found, search for a **`CreateStack`** API call.

  * Return the user identity involved in this call.
* If the call was made by a GitLab EC2 runner (or similar automation agent), return its name as the "user".

**Note:**
The solution **does not** recursively resolve GitLab runner roles to actual users.

---

### **Step 5: Finalizing the Result in extractUnderlineEmail**

If a valid user identity is found via:

* Direct user lookup
* CloudFormation stack creator trace

Then that username/email is returned. Otherwise, `None` is returned.

---

### **Step 6: Handling the Event**

Back in `handle_???_events()`:

* If a **user identity** was returned, continue processing:

  * Check if the resource was **tagged correctly**.
  * If not, **send a notification email**.
* If **no user** was found, skip further processing for the event.

---

## **Function Summary**

| Function Name                                    | Purpose                                                                                              |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| `handle_???_events()`                           | Handles events related to a specific service (e.g., S3, EC2, App Runner).                            |
| `extract_email(principal_id, event)`     | Extracts the email or user identity based on the principal ID and event source.                      |
| `stack_finder(event)`                    | Extracts the CloudFormation stack name from resource tags in the event.                              |
| `find_stack_creator(stack_name)` | Finds the CloudTrail event where the stack was created and identifies the user or agent responsible. |

---

## **Assumptions & Limitations**

* Only the **last 4 days** of CloudTrail logs are analyzed for performance and relevance.
* Resources must be **tagged with stack names** for stack tracing to work.
* The solution does **not deeply trace** automation agents (e.g., GitLab runners) back to individual users.
* If no identifying information is found, the event is skipped.








# Welcome to your CDK Python project!

This is a blank project for CDK development with Python.

The `cdk.json` file tells the CDK Toolkit how to execute your app.

This project is set up like a standard Python project.  The initialization
process also creates a virtualenv within this project, stored under the `.venv`
directory.  To create the virtualenv it assumes that there is a `python3`
(or `python` for Windows) executable in your path with access to the `venv`
package. If for any reason the automatic creation of the virtualenv fails,
you can create the virtualenv manually.

To manually create a virtualenv on MacOS and Linux:

```
$ python3 -m venv .venv
```

After the init process completes and the virtualenv is created, you can use the following
step to activate your virtualenv.

```
$ source .venv/bin/activate
```

If you are a Windows platform, you would activate the virtualenv like this:

```
% .venv\Scripts\activate.bat
```

Once the virtualenv is activated, you can install the required dependencies.

```
$ pip install -r requirements.txt
```

At this point you can now synthesize the CloudFormation template for this code.

```
$ cdk synth
```

To add additional dependencies, for example other CDK libraries, just add
them to your `setup.py` file and rerun the `pip install -r requirements.txt`
command.

## Useful commands

 * `cdk ls`          list all stacks in the app
 * `cdk synth`       emits the synthesized CloudFormation template
 * `cdk deploy`      deploy this stack to your default AWS account/region
 * `cdk diff`        compare deployed stack with current state
 * `cdk docs`        open CDK documentation

Enjoy!
