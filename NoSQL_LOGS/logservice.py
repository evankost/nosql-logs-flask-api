import logdata, administratordata as admdata
from bson.objectid import ObjectId

####################################################################################
#Find all logs with Pagination utilizing MongoDB cursor functions
####################################################################################


def get_some_logs(page,logsperpage):

    try:

        #Trim results using pagination variables
        logs = list(logdata.find_logs(page,logsperpage))

        #Convert extented-json types ObjectID and ISODate 
        #to strings so as to print log in json format.  
        for log in logs:
            log["_id"] = str(log["_id"])
            log["timestamp"] = str(log["timestamp"])
        
        #Succesful projection
        return logs,200
    
    #Unsuccesful projection of requested logs due to server internal error
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "cannot read logs"},500
        

####################################################################################
#Update Logs
####################################################################################

        
def update_log(id,updatelog,loginfo,adminupdate):

    try:

        #Check for log's existence by id        
        log = logdata.find_log(id)
        if log is None: return {"message": "log does not exist"},400

        #Update log with given id, altering requested fields
        dbResponse = logdata.update_log(id,updatelog)

        #Succesful update of log with given id
        if dbResponse.modified_count == 1:

            #Update sourceip and blockid fields in administrator's upvotedlogs
            if adminupdate:   
                for upvote in log.get('upvotes',[]):
                    admdata.add_administrator_upvote(upvote['username'],id,loginfo)

            return {"message": f"log with id {id} was updated successfully"},200
        
        #The log was not updated because the id did not match any document or no changes were required
        else:
            return {"message": "no update for log"},400
        
    #Unsuccesful update of given log due to server internal error       
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "cannot update log"},500
       

####################################################################################
#Delete Logs
####################################################################################


def delete_log(id):

    try:
        
        #Check for log's existence by id        
        log = logdata.find_log(id)
        if log is None: return {"message": "log does not exist"},400
 
        #Delete log with given id
        dbResponse = logdata.delete_log(id)

        #Succesful deletion of given log 
        if dbResponse.deleted_count == 1:
            
            #Deletion of the upvote in every administrator's upvotedlog 
            #field that has upvoted the log
            for upvote in log.get('upvotes',[]):
                admdata.delete_administrator_upvote(upvote['username'],id)

            return {"message" : f"log with id {id} was successfully deleted"},200
        
        #The log was not deleted because there were no criteria that matched
        else:
            return {"message": "log does not exist in database"},400

    #Unsuccesful deletion of given log due to server internal error
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "log was not deleted"},500
    

####################################################################################
#Insert Access Log
####################################################################################

      
def create_accesslog(accesslog):
    try:
               
        #Insertion of new log by conversion to bson format        
        dbResponse = logdata.insert_log(accesslog)

        #Succesful insertion of given log
        if dbResponse.acknowledged:
            return {"message": "access log created", "id": f"{dbResponse.inserted_id}"},200
 
        #The log was not inserted due to DB rejection
        else:
            return {"message": "log cannot be inserted"},400
    
    #Unsuccesful insertion of given log due to server internal error
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "log was not inserted"},500

        
####################################################################################
#Insert HDFS Log
####################################################################################


def create_hdfslog(hdfslog):
    try:
               
        #Insertion of new log by conversion to bson format
        dbResponse = logdata.insert_log(hdfslog)
        
        #Succesful insertion of given log
        if dbResponse.acknowledged:
            return {"message": "access log created", "id": f"{dbResponse.inserted_id}"},200
        
        #The log was not inserted due to DB rejection
        else:
            return {"message": "log cannot be inserted"},400
    
    #Unsuccesful insertion of given log due to server internal error
    except Exception as ex:
        #Server exception info 
        print(ex)

        #Client exception info
        return {"message": "log was not inserted"},500


####################################################################################