#!/usr/bin/env python3
"""
Security validation script for votingapp
This script validates the security findings identified in the security review.
"""

import re
import json
import os

def check_security_issues():
    """Check for identified security issues in the codebase"""
    issues_found = []
    
    # Check app.py for security issues
    try:
        with open('app.py', 'r') as f:
            app_content = f.read()
            
        # Check for debug mode
        if 'app.debug = True' in app_content or 'app.debug=True' in app_content or 'app.debug =True' in app_content:
            issues_found.append("CRITICAL: Debug mode enabled in app.py")
            
        # Check for permissive CORS
        if '"Access-Control-Allow-Origin": "*"' in app_content:
            issues_found.append("HIGH: Permissive CORS policy allowing all origins")
            
        # Check for print statements (information disclosure)
        print_count = len(re.findall(r'print\s*\(', app_content))
        if print_count > 0:
            issues_found.append(f"LOW: {print_count} print statements found (potential information disclosure)")
            
        # Check for hardcoded values
        if 'votingapp-restaurants' in app_content:
            issues_found.append("MEDIUM: Hardcoded default table name")
            
    except FileNotFoundError:
        issues_found.append("ERROR: app.py not found")
    
    # Check Dockerfile
    try:
        with open('Dockerfile', 'r') as f:
            dockerfile_content = f.read()
            
        # Check if running as root initially
        if 'USER' not in dockerfile_content.split('\n')[:10]:
            issues_found.append("MEDIUM: Container operations as root before user switch")
            
    except FileNotFoundError:
        issues_found.append("ERROR: Dockerfile not found")
    
    # Check DynamoDB policy
    try:
        with open('preparation/votingapp-ddb-policy.json', 'r') as f:
            policy_content = f.read()
            
        if '"dynamodb:*"' in policy_content:
            issues_found.append("HIGH: Overly broad DynamoDB permissions using wildcard")
            
    except FileNotFoundError:
        issues_found.append("ERROR: DynamoDB policy file not found")
    
    # Check requirements.txt for old versions
    try:
        with open('requirements.txt', 'r') as f:
            requirements = f.read()
            
        # Check for specific old versions
        old_versions = {
            'Flask==2.0.3': 'Flask version from 2022',
            'boto3==1.17.12': 'boto3 version from 2021',
            'botocore==1.20.12': 'botocore version from 2021'
        }
        
        for version, description in old_versions.items():
            if version in requirements:
                issues_found.append(f"HIGH: Old dependency - {description}")
                
    except FileNotFoundError:
        issues_found.append("ERROR: requirements.txt not found")
    
    return issues_found

def main():
    print("Security Validation Script for votingapp")
    print("=" * 50)
    
    issues = check_security_issues()
    
    if not issues:
        print("✅ No security issues detected by this basic scan")
    else:
        print(f"⚠️  Found {len(issues)} security issues:")
        print()
        
        critical_count = len([i for i in issues if i.startswith('CRITICAL')])
        high_count = len([i for i in issues if i.startswith('HIGH')])
        medium_count = len([i for i in issues if i.startswith('MEDIUM')])
        low_count = len([i for i in issues if i.startswith('LOW')])
        
        for issue in issues:
            if issue.startswith('CRITICAL'):
                print(f"🔴 {issue}")
            elif issue.startswith('HIGH'):
                print(f"🟠 {issue}")
            elif issue.startswith('MEDIUM'):
                print(f"🟡 {issue}")
            elif issue.startswith('LOW'):
                print(f"🔵 {issue}")
            else:
                print(f"❌ {issue}")
        
        print()
        print("Summary:")
        print(f"Critical: {critical_count}, High: {high_count}, Medium: {medium_count}, Low: {low_count}")
        print()
        print("📋 See SECURITY_FINDINGS.md for detailed analysis and remediation steps")

if __name__ == "__main__":
    main()