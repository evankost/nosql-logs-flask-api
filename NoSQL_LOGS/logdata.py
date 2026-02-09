from bson.objectid import ObjectId
from configapi import db

#Find log by id
def find_log(id):
    return  db.logs.find_one({"_id": ObjectId(id)})


#Find specific batch of pages
def find_logs(page,logsperpage):
    return db.logs.find().skip(page*logsperpage).limit(logsperpage)


#Insert log in extended json format 
def insert_log(log):

    #Convert string values to int if their fields present
    keys_num = ["status", "size", "blockid", "bsize"]
    log.update({key: int(value) for key, value in log.items() if key in keys_num})

    if "destinationip" in log: log["destinationip"] = log["destinationip"].split(',')
    return db.logs.insert_one(log)


#Delete log by id
def delete_log(id):
    return db.logs.delete_one({"_id": ObjectId(id)})


#Update some fields of log
def update_log(id,updatelog):

    #Convert string values to int if their fields present
    keys_num = ["status", "size", "bsize", "blockid"]
    updatelog.update({key: int(updatelog[key]) for key in keys_num if key in updatelog})

    return  db.logs.update_one(
                {"_id": ObjectId(id)},
                {"$set": updatelog}
            )
    
    
#Add upvote of log by id
def cast_log_upvote(id,upvote):
    return  db.logs.update_one(
                {"_id": ObjectId(id)},
                {"$addToSet": {"upvotes": upvote}}
            )


#Update upvote of a specific administrator
def add_log_upvote(id,username,admininfo):
    return  db.logs.update_one(
                {'_id': id, 'upvotes.username': username},
                {'$set': admininfo}
            )
   

#Delete upvote of a specific administrator
def delete_log_upvote(id,username):
    return  db.logs.update_one(
                {'_id': id},
                {'$pull': { 'upvotes' : {'username': username}}})


#Delete upvote of log
def delete_log_upvote(id,username):
    return  db.logs.update_one(
                {"_id": ObjectId(id)},
                {"$pull": {"upvotes": {"username": username}}}
            )  