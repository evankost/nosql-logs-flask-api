import logdata, administratordata as admdata
from bson.objectid import ObjectId

####################################################################################
#Cast upvote
####################################################################################


def cast_upvote(id,username):

    try:

        #Check for administrator's existence by username
        administrator = admdata.find_administrator(username)
        if administrator is None: return {"message":"administrator does not exist"},400
        
        #Check for log's existence by id        
        log = logdata.find_log(id)
        if log is None: return {"message" :"log does not exist"},400
    

        #Creation of a dictionary with upvote fields for the log document 
        upvote = {"username": username, "email": administrator["email"], "phonenumber": administrator["phonenumber"]}

        #Add the upvote in the relevant field of the log with the given id, using addToSet to avoid duplicates
        dbResponse = logdata.cast_log_upvote(id,upvote)

        #If the upvote is successfully inserted, some of the log fields are stored in the corresponding field (upvotedlogs)
        #of the administrator
        if dbResponse.modified_count == 1:

            upvotedlog = {"log_id": ObjectId(id)}
            if "sourceip" in log: upvotedlog["sourceip"] = log["sourceip"]
            if "blockid" in log: upvotedlog["blockid"] = int(log["blockid"])

            admdata.cast_administrator_upvote(username,upvotedlog)

            return {"message": "upvote casted successfully"},200

        #If the upvote is not inserted, a duplicate error is returned
        else:
            return {"message": f"log already upvoted by administrator {username}"},400
        
    #Unsuccesful casting of upvote due to server internal error        
    except Exception as ex:
        print(ex)
        return {"message": "Could not cast the upvote"},500


####################################################################################
#Delete upvote
####################################################################################

   
def delete_upvote(id,username):

    try:

        #Check for administrator's existence by username
        administrator = admdata.find_administrator(username)
        if administrator is None: return {"message":"administrator does not exist"},400

        
        #Check for log's existence by id        
        log = logdata.find_log(id)
        if log is None: return {"message":"log does not exist"},400

        #Delete upvote info from log with the given Id
        dbResponse = logdata.delete_log_upvote(id,username)

        #If the upvote is successfully deleted, the corresponding log info is deleted
        #from the given administrator 
        if dbResponse.modified_count == 1:

            admdata.delete_administrator_upvote(username,id)

            return {"message": "upvote deleted successfully"},200

        
        #The upvote does not exist for the given log
        else:
            return {"message": "There is no upvote for given log by administrator " + username},400
        
    #Unsuccesful casting of upvote due to server internal error        
    except Exception as ex:
        print(ex)
        return {"message": "Could not delete the upvote"},500
        
        
####################################################################################        
               