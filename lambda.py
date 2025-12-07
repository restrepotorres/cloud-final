import json
import boto3
import uuid
from datetime import datetime

# Inicializar DynamoDB
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('Tasks')  # Nombre de tu tabla DynamoDB

def lambda_handler(event, context):
    """
    Handler principal de Lambda para gestionar tareas
    """
    

    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
    }
    
    try:
        # Obtener método HTTP
        http_method = event.get('httpMethod', 'POST')
        
        # Manejar OPTIONS (preflight CORS)
        if http_method == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({'message': 'OK'})
            }
        
        # POST - Crear nueva tarea
        if http_method == 'POST':
            # Parsear el body
            body = json.loads(event.get('body', '{}'))
            
            # Validar datos
            if not body.get('title'):
                return {
                    'statusCode': 400,
                    'headers': headers,
                    'body': json.dumps({
                        'error': 'El título es requerido'
                    })
                }
            
            # Crear tarea
            task_id = str(uuid.uuid4())
            timestamp = datetime.now().isoformat()
            
            task = {
                'taskId': task_id,
                'title': body['title'],
                'description': body.get('description', ''),
                'createdAt': timestamp,
                'status': 'pending'
            }
            
            # Guardar en DynamoDB
            table.put_item(Item=task)
            
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({
                    'message': 'Tarea creada exitosamente',
                    'task': task
                })
            }
        
        # GET - Listar tareas
        elif http_method == 'GET':
            response = table.scan()
            tasks = response.get('Items', [])
            
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({
                    'tasks': tasks
                })
            }
        
        # Método no soportado
        else:
            return {
                'statusCode': 405,
                'headers': headers,
                'body': json.dumps({
                    'error': 'Método no permitido'
                })
            }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({
                'error': 'Error interno del servidor',
                'details': str(e)
            })
        }