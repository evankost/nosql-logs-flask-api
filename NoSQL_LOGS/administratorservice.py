import logdata, administratordata as admdata


####################################################################################
#Find all administrators with Pagination utilizing MongoDB cursor functions
####################################################################################


def get_some_administrators(page,logsperpage):

    try:

        #Trim results using pagination variables
        administrators = list(admdata.find_administrators(page,logsperpage))

        #Convert extented-json type ObjectID to strings 
        #so as to print administrators in json format.  
        for administrator in administrators:
            administrator["_id"] = str(administrator["_id"])
            for upvotelog in administrator["upvotedlogs"]:
                upvotelog["log_id"] = str(upvotelog["log_id"])
        
        #Succesful projection of requested to strings  with use of json.dumps() 
        #method, instead of flask.jsonify() that orders fields alphabetically 
        return administrators,200
    
    #Unsuccesful projection of requested administrators due to server internal error
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "cannot read logs"},500
    

####################################################################################
#Insert Administrator
####################################################################################


def create_administrator(administrator):
    try:

        #Check if administrator username exists
        admin = admdata.find_administrator(administrator["username"])
        if admin is not None: 
            return {"message": "Username already exists, please provide different credentials."},200

               
        #Insertion of new administrator by conversion to bson format        
        dbResponse = admdata.insert_administrator(administrator)

        #Succesful insertion of administrator
        if dbResponse.acknowledged:
            return {"message": "administrator created", "id": f"{dbResponse.inserted_id}"},200
   
        #Administrator was not inserted due to DB rejection
        else :
            return {"message": "administrator cannot be inserted"},400
    
    #Unsuccesful insertion of the administrator due to server internal error
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "administrator was not inserted"},500
        

####################################################################################
#Update Administrators
####################################################################################

      
def update_administrator(username,updateadmin,admininfo,logupdate):
    try:

        #Check if administrator exists
        administrator = admdata.find_administrator(username)
        if administrator is None: 
            return {"message": "There is no such administrator"},200
        
        #Update administrator with given username, altering requested fields
        dbResponse = admdata.update_administrator(username,updateadmin)

        #Succesful update of administrator with given username
        if dbResponse.modified_count == 1:

            #Update email and phonenumber fields in log's upvotes
            if logupdate:   
                for upvotelog in administrator.get('upvotedlogs',[]):
                    logdata.add_log_upvote(upvotelog['log_id'],username,admininfo)
                
            return {"message": f"administrator with username {username} was updated successfully"},200
        
        #The administrator was not updated due to no updates or DB restrictions
        else:
            return {"message": "nothing to update for administrator"},400
        
    #Unsuccesful update of given administrator due to server internal error       
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "cannot update administrator"},500
        
        
####################################################################################
#Delete Administrators
####################################################################################

     
def delete_administrator(username):
    try:

        #Check if administrator exists
        administrator = admdata.find_administrator(username)
        if administrator is None: 
            return {"message": "There is no such administrator"},200
        
        #Attempt for deletion of the given administrator
        dbResponse = admdata.delete_administrator(username)

        #Deletion of upvotes of given administrator, from every log that he has upvoted   
        for upvotelog in administrator.get('upvotedlogs',[]):
            logdata.delete_log_upvote(upvotelog['log_id'],username)                

        #Succesful deletion of given administrator
        if dbResponse.deleted_count == 1:
            return {"message": f"administrator with username {username} was deleted successfully"},200
        
        #The administrator was not deleted due to DB restrictions
        else:
            return {"message": f"DB rejected the deletion of administrator {username}"},400
        
    #Unsuccesful deletion of given administrator due to server internal error       
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "cannot delete administrator"},500
