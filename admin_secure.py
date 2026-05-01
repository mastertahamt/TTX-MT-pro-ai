import os
import jwt
from datetime import datetime, timedelta

# Secret key for encoding and decoding the JWT
SECRET_KEY = os.getenv('JWT_SECRET_KEY')

# Function to create a JWT token

def create_token(user_id):
    expiration = datetime.utcnow() + timedelta(hours=1)  # Token expires in 1 hour
    token = jwt.encode({'user_id': user_id, 'exp': expiration}, SECRET_KEY, algorithm='HS256')
    return token

# Function to verify a JWT token

def verify_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return None  # Token has expired
    except jwt.InvalidTokenError:
        return None  # Invalid token

# Example usage
if __name__ == '__main__':
    user_id = 'test_user'
    token = create_token(user_id)
    print(f'Generated Token: {token}')
    verified_user_id = verify_token(token)
    print(f'Verified User ID: {verified_user_id}')