import os
from getpass import getpass
import mysql.connector


def connect(server_only=False):
    args = dict(user=os.getenv('MYSQL_USER', 'root'), host=os.getenv('MYSQL_HOST', 'localhost'),
                port=int(os.getenv('MYSQL_PORT', '3306')), connection_timeout=10)
    if 'MYSQL_SOCKET' in os.environ:
        args['unix_socket'] = os.environ['MYSQL_SOCKET']
    if 'MYSQL_PASSWORD' not in os.environ:
        os.environ['MYSQL_PASSWORD'] = getpass('MySQL password: ')
    if not server_only:
        args['database'] = os.getenv('MYSQL_DATABASE', 'yelp_project')
    return mysql.connector.connect(**args, password=os.environ['MYSQL_PASSWORD'])
