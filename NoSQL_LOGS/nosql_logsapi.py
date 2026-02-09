from flask import Flask, Response, request
from datetime import datetime
from configapi import mongo
import json
import pytz

import logservice, administratorservice, upvoteservice, queryservice


app = Flask (__name__)


#Definition of the response decorator. The formatting is accomplished 
#using the json.dumps() method instead of flask.jsonify(), as the latter
#organizes fields in alphabetical order.
def response(func):

    def wrapper(*args, **kwargs):

        # Invoke the corresponding function and get the results
        message, status = func(*args, **kwargs)

        # Projection of results
        return Response(
            response=json.dumps(message),
            status=status,
            mimetype="application/json"
        )
    
    return wrapper


#MongoDB Connection Settings
try:
    #Triggers the exception
    mongo.server_info()

    print("Successfully Connected to the Database")

#Warning for no DB connection
except Exception as e: 
    print(f"Could not Connect to the Database. Error: {str(e)}")


####################################################################################
#Find all logs with Pagination utilizing MongoDB cursor functions
####################################################################################
    

@response
@app.get("/logs")
def get_some_logs():

    #Parameters used for pagination 
    page = int(request.form["page"]) if "page" in request.form else 0
    logsperpage = 50

    #Invoke corresponding service function and project results
    return logservice.get_some_logs(page,logsperpage)


####################################################################################
#Update Logs
####################################################################################
    

@response
@app.patch("/logs")
def update_log():

    #Id of log for update is a mandatory requested field 
    id = request.form["id"]

    #Creation of a dictionary with the requested update fields, if no fields are
    #requested the dictionary is empty and no update takes place. 
    updatelog = {key: request.form[key] for key in [
        "username", "userid", "timestamp", "type", "specific_type",
        "resource", "status", "size", "referer", "version",
        "destinationip", "bsize", "sourceip", "blockid"
    ] if key in request.form}

    loginfo = {"upvotedlogs.$.{}".format(key): value for key, value in updatelog.items() if key in ["sourceip", "blockid"]}

    #Propagation of log's updates of upvote information if needed    
    adminupdate = bool(loginfo)

    #Invoke corresponding service function and project results
    return logservice.update_log(id,updatelog,loginfo,adminupdate)


####################################################################################
#Delete Logs
####################################################################################
    

@response
@app.delete("/logs")
def delete_log():

    #Id of log for deletion is a mandatory requested field 
    id = request.form["id"]

    #Invoke corresponding service function and project results
    return logservice.delete_log(id)


####################################################################################
#Insert Access Log
####################################################################################


@response
@app.post("/accesslog")
def create_accesslog():
          
    #Create a dictionary in extended-json format with provided fields and values, 
    #existence check for mandatory fields is ommited
    accesslog = {
        "sourceip": request.form["sourceip"],
        "type": request.form["type"],
        "specific_type": request.form["specific_type"],
        "timestamp": datetime.fromisoformat(datetime.now(pytz.utc).isoformat())
    }

    optional = ["username", "userid", "resource", "referer", "version", "status", "size"]
    accesslog.update({key: request.form.get(key) for key in optional if key in request.form})

    #Invoke corresponding service function and project results
    return logservice.create_accesslog(accesslog)


####################################################################################
#Insert HDFS Log
####################################################################################


@response
@app.post("/hdfslog")
def create_hdfslog():

    #Create a dictionary in extended-json format with provided fields and values, 
    #existence check for mandatory fields is ommited
    hdfslog = {
        "type": request.form["type"],
        "specific_type": request.form["specific_type"],
        "timestamp": datetime.fromisoformat(datetime.now(pytz.utc).isoformat())
    }

    optional_keys = ["sourceip", "blockid", "destinationip", "bsize"]
    hdfslog.update({key: request.form.get(key) for key in optional_keys if key in request.form})

    #Invoke corresponding service function and project results            
    return logservice.create_hdfslog(hdfslog)
    

####################################################################################
#Find all administrators with Pagination utilizing MongoDB cursor functions
####################################################################################
    

@response
@app.get("/administrators")
def get_some_administratorss():

    #Parameters used for pagination 
    page = int(request.form["page"]) if "page" in request.form else 0
    logsperpage = 5

    #Invoke corresponding service function and project results
    return administratorservice.get_some_administrators(page,logsperpage)


####################################################################################
#Insert Administrator
####################################################################################


@response
@app.post("/administrators")
def create_administrator():
        
    #Create a dictionary in extended-json format with mandatory provided fields and values
    administrator = {"username": request.form["username"], "firstname": request.form["firstname"], 
                    "lastname": request.form["lastname"], "email": request.form["email"], 
                    "phonenumber": request.form["phonenumber"], "address": request.form["address"]}

    #Invoke corresponding service function and project results
    return administratorservice.create_administrator(administrator)


####################################################################################
#Update Administrators
####################################################################################
    

@response
@app.patch("/administrators")
def update_administrator():
        
    #Username of the administrator update is a mandatory requested field 
    username = request.form["username"]

    #Creation of a dictionary with the requested update fields, if no fields are
    #requested the dictionary is empty and no update takes place. 
    updateadmin = {key: request.form[key] for key in [
        "firstname", "lastname", "address", "email", "phonenumber"
        ] if key in request.form}
    
    admininfo = {f"upvotes.$.{key}": request.form[key] for key in ["email", "phonenumber"] if key in request.form}

    #Propagation of administrator's updates of upvote information if needed        
    logupdate = bool(admininfo)

    #Invoke corresponding service function and project results
    return administratorservice.update_administrator(username,updateadmin,admininfo,logupdate)  


####################################################################################
#Delete Administrators
####################################################################################
    

@response
@app.delete("/administrators")
def delete_administrator():
        
    #Username of the administrator to delete is a mandatory requested field 
    username = request.form["username"]

    #Invoke corresponding service function and project results
    return administratorservice.delete_administrator(username)
    

####################################################################################
#Cast upvote
####################################################################################
    

@response
@app.post("/upvote")
def cast_upvote():

    #Id of log to upvote and the username of administrator are mandatory requested fields
    id = request.form["log_id"]
    username = request.form["username"]

    #Invoke corresponding service function and project results
    return upvoteservice.cast_upvote(id,username)


####################################################################################
#Delete upvote
####################################################################################
    

@response
@app.delete("/upvote")
def delete_upvote():

    #Id of log to upvote and the username of administrator are mandatory requested fields
    id = request.form["log_id"]
    username = request.form["username"]

    #Invoke corresponding service function and project results
    return upvoteservice.delete_upvote(id,username)
 
    
####################################################################################
#1.
#Find the total logs per type that were created within a specified time range and 
#sort them in a descending order. Please note that individual files may log actions
#of more than one type.
####################################################################################


@response
@app.get("/typelogs")
def type_logs():
    
    #Start and end dates are mandatory requested fields
    start_date = datetime.fromisoformat(request.form["start_date"])
    end_date = datetime.fromisoformat(request.form["end_date"])

    #Invoke corresponding service function and project results   
    return queryservice.type_logs(start_date,end_date)


####################################################################################
#2.
#Find the number of total requests per day for a specific log type and time range.
####################################################################################


@response
@app.get("/typeday")
def type_day_logs():

    #Type, start and end dates are mandatory requested fields
    type = request.form["type"]
    start_date = datetime.fromisoformat(request.form["start_date"])
    end_date = datetime.fromisoformat(request.form["end_date"])

    #Invoke corresponding service function and project results 
    return queryservice.type_day_logs(type,start_date,end_date)


####################################################################################
#3.
#Find the three most common logs per source IP for a specific day.
####################################################################################


@response
@app.get("/commonlogs")
def common_logs():

    #Transformation of input day into day interval
    input_date = datetime.strptime(request.form["day"], "%Y-%m-%d")
    start = input_date.replace(hour = 0, minute = 0, second = 0, microsecond = 0, tzinfo = pytz.utc)
    end = input_date.replace(hour = 23, minute = 59, second = 59, microsecond = 999, tzinfo = pytz.utc)
    start_date = datetime.fromisoformat(start.isoformat())
    end_date = datetime.fromisoformat(end.isoformat())
    
    #Invoke corresponding service function and project results
    return queryservice.common_logs(start_date,end_date)


####################################################################################
#4.
#Find the two least common HTTP methods with regards to a given time range.
####################################################################################


@response
@app.get("/leastcommon")
def least_common_methods():

    #Start and end dates are mandatory requested fields
    start_date = datetime.fromisoformat(request.form["start_date"])
    end_date = datetime.fromisoformat(request.form["end_date"])

    #Invoke corresponding service function and project results
    return queryservice.least_common_methods(start_date,end_date)


####################################################################################
#5.
#Find the referers (if any) that have led to more than one resources
####################################################################################


@response
@app.get("/referers")
def referers_resources():

    #Invoke corresponding service function and project results
    return queryservice.referers_resources()


####################################################################################
#6.
#Find the blocks that have been replicated the same day that they have also been served.
####################################################################################


@response
@app.get("/replicatedserved")
def replicated_served():

    #Invoke corresponding service function and project results
    return queryservice.replicated_served()


####################################################################################
#7.
#Find the fifty most upvoted logs for a specific day.
####################################################################################


@response
@app.get("/dayupvoted")
def day_upvoted_logs():


    #Transformation of input day into day interval
    input_date = datetime.strptime(request.form["day"], "%Y-%m-%d")
    start = input_date.replace(hour = 0, minute = 0, second = 0, microsecond = 0, tzinfo = pytz.utc)
    end = input_date.replace(hour = 23, minute = 59, second = 59, microsecond = 999, tzinfo = pytz.utc)
    start_date = datetime.fromisoformat(start.isoformat())
    end_date = datetime.fromisoformat(end.isoformat())
    
    #Invoke corresponding service function and project results  
    return queryservice.day_upvoted_logs(start_date,end_date)


####################################################################################
#8.
#Find the fifty most active administrators, with regard to the total number of upvotes.
####################################################################################


@response
@app.get("/activeadmin")
def active_administrators():

    #Invoke corresponding service function and project results
    return queryservice.active_administrators()
    

####################################################################################
#9.
#Find the top fifty administrators, with regard to the total number of source IPs for
#which they have upvoted logs.
####################################################################################


@response
@app.get("/sourceipadmin")
def ip_administrators():

    #Invoke corresponding service function and project results
    return queryservice.ip_administrators()
    

####################################################################################
#10.
#Find all logs for which the same e-mail has been used for more than one usernames when
#casting an upvote.
####################################################################################


@response
@app.get("/emailused")
def same_email_logs():

    #Invoke corresponding service function and project results
    return queryservice.same_email_logs()
 

####################################################################################
#11.
#Find all the block ids for which a given name has casted a vote for a log involving it.
####################################################################################


@response
@app.get("/blockadmin")
def block_administrators():

    #Username of the administrator is a mandatory requested field
    username = request.form["username"]

    #Invoke corresponding service function and projection of results
    return queryservice.block_administrators(username)
  

####################################################################################


if __name__ == "__main__":
    app.run(port = 80, debug = True)
