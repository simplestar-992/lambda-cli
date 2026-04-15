#!/usr/bin/env python3
"""
Lambda CLI - AWS Lambda function management
Deploy, invoke, and manage Lambda functions
"""
import sys
import os
import boto3
import json
import base64

def list_functions():
    lambda_client = boto3.client('lambda')
    for func in lambda_client.list_functions()['Functions']:
        print(f"{func['FunctionName']:<30} {func['Runtime']:<10} {func['MemorySize']}MB {func['Timeout']}s")

def invoke_function(function_name, payload="{}", invocation_type="RequestResponse"):
    lambda_client = boto3.client('lambda')
    result = lambda_client.invoke(
        FunctionName=function_name,
        InvocationType=invocation_type,
        Payload=payload
    )
    if result['StatusCode'] == 200:
        response = json.loads(result['Payload'].read().decode())
        print(json.dumps(response, indent=2))
    return result

def deploy_function(function_name, zip_path, handler, runtime="python3.9", timeout=30, memory=128):
    lambda_client = boto3.client('lambda')
    with open(zip_path, 'rb') as f:
        zip_bytes = f.read()
    
    try:
        response = lambda_client.create_function(
            FunctionName=function_name,
            Runtime=runtime,
            Handler=handler,
            Code={'ZipFile': zip_bytes},
            Timeout=timeout,
            MemorySize=memory,
            Publish=True
        )
        print(f"Deployed: {response['FunctionArn']}")
    except lambda_client.exceptions.ResourceConflictException:
        print("Function exists, use update instead")

def update_function(function_name, zip_path):
    lambda_client = boto3.client('lambda')
    with open(zip_path, 'rb') as f:
        zip_bytes = f.read()
    lambda_client.update_function_code(FunctionName=function_name, ZipFile=zip_bytes, Publish=True)
    print(f"Updated: {function_name}")

def delete_function(function_name):
    lambda_client = boto3.client('lambda')
    lambda_client.delete_function(FunctionName=function_name)
    print(f"Deleted: {function_name}")

def main():
    if len(sys.argv) < 2:
        print("Usage: lambda <list|invoke|deploy|update|delete> [args]")
        sys.exit(1)
    
    cmd = sys.argv[1]
    if cmd == "list":
        list_functions()
    elif cmd == "invoke" and len(sys.argv) > 2:
        payload = sys.argv[3] if len(sys.argv) > 3 else "{}"
        invoke_function(sys.argv[2], payload)
    elif cmd == "deploy" and len(sys.argv) > 4:
        deploy_function(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "update" and len(sys.argv) > 3:
        update_function(sys.argv[2], sys.argv[3])
    elif cmd == "delete" and len(sys.argv) > 2:
        delete_function(sys.argv[2])

if __name__ == "__main__":
    main()
