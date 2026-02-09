from configapi import db
     

####################################################################################
#1.
#Find the total logs per type that were created within a specified time range and 
#sort them in a descending order. Please note that individual files may log actions
#of more than one type.
####################################################################################


def type_logs(start_date,end_date):

    return db.logs.aggregate([
                {
                    "$match": {
                        "timestamp": {
                            "$gte": start_date,
                            "$lte": end_date
                        }
                    }
                },
                {
                    "$group": {
                        "_id": "$specific_type",
                        "total": {"$sum": 1}
                    }
                },
                {
                    "$sort": {"total": -1}
                },
                {
                    "$project": {
                        "_id": 0,
                        "type": "$_id",
                        "total": 1
                    }
                }
            ])
            
            
####################################################################################
#2.
#Find the number of total requests per day for a specific log type and time range.
####################################################################################


def type_day_logs(type,start_date,end_date):

    return  db.logs.aggregate([
                {
                    "$match": {
                        "specific_type": type,
                        "timestamp": {
                            "$gte": start_date,
                            "$lte": end_date
                        }
                    }
                },
                {
                    "$group": {
                        "_id": {
                        "year": { "$year": "$timestamp" },
                        "month": { "$month": "$timestamp" },
                        "day": { "$dayOfMonth": "$timestamp" }
                        },
                        "totalRequests": { "$sum": 1 }
                    }
                },
                {
                    "$sort": { "_id.year": 1, "_id.month": 1, "_id.day": 1 }
                },
                {
                    "$project": {
                        "_id": 0,
                        f"requests_per_day for type {type}": "$_id",
                        "totalRequests": 1
                    }
                }
            ])
            
            

####################################################################################
#3.
#Find the three most common logs per source IP for a specific day.
####################################################################################


def common_logs(start_date,end_date):
  
    return  db.logs.aggregate([
                {
                    "$match": {
                        "timestamp": {
                            "$gte": start_date,
                            "$lte": end_date
                        },
                        "sourceip": {"$exists": "true"}
                    }
                },
                {
                    "$group": {
                        "_id": "$sourceip",
                        "count": { "$sum": 1 }
                    }
                },
                {
                    "$sort": {
                        "count": -1
                    }
                },
                {
                    "$limit": 3
                },
                {
                    "$project": {
                        "_id": 0,
                        "sourceip": "$_id",
                        "total_logs" : "$count"
                    }
                }
            ])
            
            
####################################################################################
#4.
#Find the two least common HTTP methods with regards to a given time range.
####################################################################################


def least_common_methods(start_date,end_date):

    return  db.logs.aggregate([
                {
                    "$match": {
                        "timestamp": {
                            "$gte": start_date,
                            "$lte": end_date
                        },
                        "specific_type": {"$in": ["GET", "OPTIONS", "HEAD", "CONNECT", "PUT", "SEARCH", "POST", "PATCH", "DELETE"]}
                    }
                },
                {
                    "$group": {
                    "_id": "$specific_type",
                    "count": { "$sum": 1 }
                    }
                },
                {
                    "$sort": { "count": 1 }
                },
                {
                    "$limit": 2
                },                
                {
                    "$sort": { "count": -1 }
                },
                {
                    "$project": {
                        "_id": 0,
                        "method": "$_id",
                        "count": 1
                    }
                }
            ])


####################################################################################
#5.
#Find the referers (if any) that have led to more than one resources
####################################################################################


def referers_resources():
    return db.logs.aggregate([
                {
                    "$match": {
                        "referer": {"$exists": "true"},
                        "resource": {"$exists": "true"}
                    }
                },
                {
                    "$group": {
                        "_id": {
                        "referer": "$referer",
                        "resource": "$resource"
                        },
                        "count": {"$sum": 1}
                    }
                },
                {
                    "$group": {
                        "_id": "$_id.referer",
                        "totalResources": {"$sum": 1}
                    }
                },
                {
                    "$match": {
                        "totalResources": {"$gt": 1}
                    }
                },
                {
                    "$sort": { "totalResources": -1 }
                },
                {
                    "$project": {
                        "_id": 0,
                        "referer": "$_id",
                        "totalResources": 1
                    }
                }
            ])


####################################################################################
#6.
#Find the blocks that have been replicated the same day that they have also been served.
####################################################################################


def replicated_served():

    return  db.logs.aggregate([
                {
                    "$match": {
                        "specific_type": 'replicate'
                    }
                },
                {
                    "$lookup": {
                        "from": 'logs',
                        "let": {"blockid": '$blockid', "day": {"$dayOfMonth": '$timestamp'}},
                        "pipeline": [
                            {
                                "$match": {
                                    "$expr": {
                                        "$and": [
                                            {"$eq": ['$blockid', '$$blockid']},
                                            {"$eq": [{"$dayOfMonth": '$timestamp'}, '$$day']},
                                            {"$eq": ['$specific_type', 'served']}
                                        ]
                                    }
                                }
                            }
                        ],
                        "as": 'matched_logs'
                    }
                },
                {
                    "$match": {
                        "matched_logs": {"$ne": []}
                    }
                },
                {      
                    "$group": {
                        "_id": '$blockid'
                    }
                },
                {
                    "$sort": { "_id": -1 }
                },
                {
                    "$project": {
                        "_id": 0,
                        "blockid": '$_id'
                    }
                }
            ])


####################################################################################
#7.
#Find the fifty most upvoted logs for a specific day.
####################################################################################


def day_upvoted_logs(start_date,end_date):
    
    return  db.logs.aggregate([
                {
                    "$match": {
                        "timestamp": {
                            "$gte": start_date,
                            "$lte": end_date
                        },
                        "upvotes": {"$exists": True, "$ne": []}
                    }
                },
                {
                    "$addFields": {
                        "total_upvotes": {"$size": "$upvotes"}
                    }
                },
                {
                    "$sort": {"total_upvotes": -1}
                },
                {
                    "$limit": 50
                },
                {
                    "$project": {
                        "total_upvotes": 1,
                        "type": 1
                    }
                }
            ])


####################################################################################
#8.
#Find the fifty most active administrators, with regard to the total number of upvotes.
####################################################################################


def active_administrators():

    return  db.administrators.aggregate([
                {
                    "$match": {
                        "upvotedlogs": {"$exists": True, "$ne": []}
                    }
                },
                {
                    "$addFields": {
                        "total_upvotes": {"$size": "$upvotedlogs"}
                    }
                },
                {
                    "$sort": {"total_upvotes": -1}
                },
                {
                    "$limit": 50
                },
                {
                    "$project": {
                        "_id": 0,
                        "username": 1,
                        "total_upvotes": 1
                    }
                }
            ])
    

####################################################################################
#9.
#Find the top fifty administrators, with regard to the total number of source IPs for
#which they have upvoted logs.
####################################################################################


def ip_administrators():

    return  db.administrators.aggregate([
                {
                    "$match": {
                        "upvotedlogs": {"$exists": True, "$ne": []}
                    }
                },
                {
                    "$unwind": "$upvotedlogs"
                },
                {
                    "$group": {
                        "_id": "$_id",
                        "username": {"$first": "$username"},
                        "total_IPs": {"$addToSet": "$upvotedlogs.sourceip"},
                        "total_upvotes": {"$sum": 1}
                    }
                },
                {
                    "$addFields": {
                        "total_IPs_size": { "$size": "$total_IPs" }
                    }
                },
                                {
                    "$sort": {"total_IPs_size": -1}
                },
                {
                    "$limit": 50
                },
                {
                    "$project": {
                        "_id": 0,
                        "username": 1,
                        "total_source_IPs": "$total_IPs_size",
                        "total_upvotes": 1
                    }
                }
            ])


####################################################################################
#10.
#Find all logs for which the same e-mail has been used for more than one usernames when
#casting an upvote.
####################################################################################


def same_email_logs():

    return  db.administrators.aggregate([
                    {
                        "$group": {
                            "_id": "$email",
                            "count": { "$sum": 1 },
                            "docs": { "$push": "$$ROOT" }
                        }
                    },
                    {
                        "$match": {
                            "count": { "$gt": 1 }
                        }
                    },
                    {
                        "$unwind": "$docs"
                    },
                    {
                        "$replaceRoot": { "newRoot": "$docs" }
                    },        
                    {
                        "$unwind": "$upvotedlogs"
                    },
                    {
                        "$group": {
                        "_id": {
                            "email": "$email",
                            "log_id": "$upvotedlogs.log_id"
                        },
                        "usernames": { "$addToSet": "$username" },
                        "count": { "$sum": 1 }
                        }
                    },
                    {
                        "$match": {
                        "count": { "$gt": 1 }
                        }
                    },
                    {
                        "$project": {
                            "_id": 0,
                            "usernames": 1,
                            "email": "$_id.email",
                            "log_id": "$_id.log_id"
                        }
                    }
                ])
    

####################################################################################
#11.
#Find all the block ids for which a given name has casted a vote for a log involving it.
####################################################################################


def block_administrators(username):

    return db.administrators.aggregate([
                {
                    "$match": {
                        "username": username
                    }
                },
                {
                    "$unwind": "$upvotedlogs"
                },
                {
                    "$match": {
                        "upvotedlogs.blockid": {"$exists": True}
            }
                },
                {
                    "$group": {
                        "_id": "$username",
                        "block_ids": {"$addToSet": "$upvotedlogs.blockid"}
                    }
                },
                {
                    "$project": {
                        "_id": 0,
                        "username": "$_id",
                        "block_ids": 1
                    }
                }   
            ])


####################################################################################