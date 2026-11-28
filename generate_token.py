#!/usr/bin/env python3
"""
Generate a static JWT token for frontend authentication
"""
from auth import generate_static_token

if __name__ == "__main__":
    # Generate token valid for 1 year
    token = generate_static_token(subject="frontend-app", days_valid=365)

    print("=" * 70)
    print("JWT TOKEN GENERATED SUCCESSFULLY")
    print("=" * 70)
    print("\nYour JWT Token (copy this to your frontend):")
    print("-" * 70)
    print(token)
    print("-" * 70)
    print("\nUse this token in your frontend Authorization header:")
    print(f"Authorization: Bearer {token}")
    print("=" * 70)
