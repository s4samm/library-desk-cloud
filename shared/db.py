#DynamoDB client/resource and helper functions (seed_items, sign_in_student, get_student, list_all_items, borrow_items, return_item).
import boto3
from boto3.dynamodb.conditions import Attr
from botocore.exceptions import ClientError
from datetime import datetime, timezone
from shared.config import AWS_REGION, LOANS_TABLE, STUDENTS_TABLE

#To connect Dynamo DB using the IAM Role
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
students_table = dynamodb.Table(STUDENTS_TABLE)
loans_table = dynamodb.Table(LOANS_TABLE)

def now_iso():
    return datetime.now(timezone.utc).isoformat()

def seed_items(): #library items if the library loans are currently empty
    starter_items = [
        {"item_id": "PB-01", "title": "PowerBank 10000mAh", "category": "Electronics"},
        {"item_id": "PB-02", "title": "PowerBank 20000mAh", "category": "Electronics"},
        {"item_id": "CAM-01", "title": "Canon DSLR Camera", "category": "Media"},
        {"item_id": "KEY-01", "title": "Study Room 101 Key", "category": "Rooms"},
        {"item_id": "KEY-02", "title": "Study Room 102 Key", "category": "Rooms"},
    
    ]   
    
    for item in starter_items:
        try:
            loans_table.put_item(
                Item={
                    "item_id": item["item_id"],
                    "title": item["title"],
                    "category": item["category"],
                    "status": "available",
                    "holder_student_id": None,
                    "updated_at": now_iso(),
                },
                ConditionExpression= "attribute_not_exists(item_id)",
            )
        except ClientError as e:
            if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
        

def sign_in_student(student_id, name=""): #creates/updates a student session in LibraryStudents
    user_id = student_id.strip()
    user_name = name.strip()
    
    existing = get_student(user_id)
    final_name = user_name or (existing.get("name") if existing else "")
    
    student_record = {
        "student_id": user_id,
        "name": final_name,
        "signed_in": True,
        "signed_in_at": now_iso(),
        
    }
    students_table.put_item(Item=student_record)
    return student_record

def get_student(student_id): #gets student records using student_id or none
    response = students_table.get_item(
        Key={"student_id": student_id.strip()}, ConsistentRead=True
    )
    return response.get("Item")

def list_all_items(): #returns all items in Library Loans
    response = loans_table.scan(ConsistentRead=True)
    items = response.get("Items", [])
    
    while "LastEvaluatedKey" in response:
        response = loans_table.scan(
            ConsistentRead=True, ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        items.extend(response.get("Items", []))
        
    return items

def borrow_items(item_id, student_id): #marks any available item as borrowed by student_id
    item = item_id.strip()
    student = student_id.strip()
    
    try:
        response = loans_table.update_item(
            Key={"item_id": item},
            UpdateExpression=(
                "SET #st = :borrowed, holder_student_id = :sid, updated_at = :ts"
            ),
            ConditionExpression=Attr("status").eq("available"),
            ExpressionAttributeNames={"#st": "status"},
            ExpressionAttributeValues={
                ":borrowed" : "borrowed",
                ":sid" : student,
                ":ts" : now_iso(),
            },
            ReturnValues="ALL_NEW",
        )
        return {"ok": True, "item": response["Attributes"]}
    except ClientError as e: 
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return{"ok": False, "error": "Item is not Available"}
        raise
        

def return_item(item_id, student_id): #marks a borrowed item as available again
    item = item_id.strip()
    student = student_id.strip()
    
    try:
        response = loans_table.update_item(
            Key={"item_id": item},
            UpdateExpression=(
                "SET #st = :available, holder_student_id = :none, updated_at = :ts"
            ),
            ConditionExpression=(
                Attr("status").eq("borrowed") & Attr("holder_student_id").eq(student)
            ),
            ExpressionAttributeNames={"#st": "status"},
            ExpressionAttributeValues={
                ":available" : "available",
                ":none" : None,
                ":ts" : now_iso(),
            },
            ReturnValues="ALL_NEW",
        )
        return {"ok": True, "item": response["Attributes"]}
    except ClientError as e: 
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return {"ok": False, "error": "Item is not borrowed by this student"}
        raise
