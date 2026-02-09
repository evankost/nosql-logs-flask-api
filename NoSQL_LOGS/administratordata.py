from bson.objectid import ObjectId
from configapi import db


#Find administrator by username
def find_administrator(username):
    return db.administrators.find_one({"username": username})


#Find specific batch of pages
def find_administrators(page,logsperpage):
    return db.administrators.find().skip(page*logsperpage).limit(logsperpage)


#Insert administrator in extended json format 
def insert_administrator(administrator): 
    return db.administrators.insert_one(administrator)


#Delete administrator by username
def delete_administrator(username):
    return db.administrators.delete_one({"username": username})


#Update administrator with given username and changing fields
def update_administrator(username,updateadmin):
    return  db.administrators.update_one(
                {"username": username},
                {"$set": updateadmin}
            )


#Cast upvote of administrator
def cast_administrator_upvote(username,upvotedlog):
    return  db.administrators.update_one(
                {"username": username},
                {"$addToSet": {"upvotedlogs": upvotedlog}}
            )


#Update upvote of administrator
def add_administrator_upvote(username,id,loginfo):
    if "upvotedlogs.$.blockid" in loginfo: loginfo["upvotedlogs.$.blockid"] = int(loginfo["upvotedlogs.$.blockid"])
    
    return  db.administrators.update_one(
                {'username': username, 'upvotedlogs.log_id': ObjectId(id)},
                {'$set': loginfo}
            )


#Delete upvote of administrator
def delete_administrator_upvote(username,id):
    return  db.administrators.update_one(
                {"username": username},
                {"$pull": {"upvotedlogs": {"log_id": ObjectId(id)}}}
            )   

