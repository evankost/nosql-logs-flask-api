import querydata, administratordata as admdata


####################################################################################
#1.
#Find the total logs per type that were created within a specified time range and 
#sort them in a descending order. Please note that individual files may log actions
#of more than one type.
####################################################################################


def type_logs(start_date,end_date):
    
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        typelogs = list(querydata.type_logs(start_date,end_date))

        #Return the array of documents for projection in json format
        return typelogs,200

    #Unsuccessful document retrieval due to server internal error 
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch logs per type"},500


####################################################################################
#2.
#Find the number of total requests per day for a specific log type and time range.
####################################################################################


def type_day_logs(type,start_date,end_date):
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        typelogsday = list(querydata.type_day_logs(type,start_date,end_date))

        #Return the array of documents for projection in json format
        return typelogsday,200

    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch logs per type and day"},500


####################################################################################
#3.
#Find the three most common logs per source IP for a specific day.
####################################################################################


def common_logs(start_date,end_date):
  
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        commonlogs = list(querydata.common_logs(start_date,end_date))

        #Return the array of documents for projection in json format
        return commonlogs,200
    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch common logs"},500


####################################################################################
#4.
#Find the two least common HTTP methods with regards to a given time range.
####################################################################################


def least_common_methods(start_date,end_date):

    #Excecute the MongoDB query and import all the documents of the cursor in an array
    try:
        leastcommon = list(querydata.least_common_methods(start_date,end_date))

        #Return the array of documents for projection in json format
        return leastcommon,200
    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch least common methods"},500


####################################################################################
#5.
#Find the referers (if any) that have led to more than one resources
####################################################################################


def referers_resources():
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        referers = list(querydata.referers_resources())

        #Return the array of documents for projection in json format
        return referers,200

    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch referers"},500


####################################################################################
#6.
#Find the blocks that have been replicated the same day that they have also been served.
####################################################################################


def replicated_served():

    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        blockids = list(querydata.replicated_served())

        #Return the array of documents for projection in json format
        return blockids,200
    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch blockids day-replicated-served"},500


####################################################################################
#7.
#Find the fifty most upvoted logs for a specific day.
####################################################################################


def day_upvoted_logs(start_date,end_date):
    
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        upvotedlogs = list(querydata.day_upvoted_logs(start_date,end_date))

        #Return the array of documents for projection in json format       
        for log in upvotedlogs:
            log["_id"] = str(log["_id"])
        return upvotedlogs,200
    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch day upvoted logs"},500


####################################################################################
#8.
#Find the fifty most active administrators, with regard to the total number of upvotes.
####################################################################################


def active_administrators():
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        administrators = list(querydata.active_administrators())

        #Return the array of documents for projection in json format
        return administrators,200
    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch most active administrators"},500
    

####################################################################################
#9.
#Find the top fifty administrators, with regard to the total number of source IPs for
#which they have upvoted logs.
####################################################################################


def ip_administrators():
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        administrators = list(querydata.ip_administrators())

        #Return the array of documents for projection in json format
        return administrators,200
    
    #Unsuccessful document retrieval due to server internal error    
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch most source ip active administrators"},500
    

####################################################################################
#10.
#Find all logs for which the same e-mail has been used for more than one usernames when
#casting an upvote.
####################################################################################


def same_email_logs():
    try:

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        maillogs = list(querydata.same_email_logs())

        #Return the array of documents for projection in json format
        for log in maillogs:
            log["log_id"] = str(log["log_id"])
        return maillogs,200
    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": "could not fetch most source ip active administrators"},500
    

####################################################################################
#11.
#Find all the block ids for which a given name has casted a vote for a log involving it.
####################################################################################


def block_administrators(username):
    try:

        #Check if administrator exists
        administrator = admdata.find_administrator(username)
        if administrator is None: 
            return {"message": "There is no such administrator"},200

        #Excecute the MongoDB query and import all the documents of the cursor in an array
        blockid = list(querydata.block_administrators(username))

        #Return the array of documents for projection in json format
        return blockid,200
    
    #Unsuccessful document retrieval due to server internal error
    except Exception as ex:
        print(ex)
        return {"message": f"could not fetch blocids for administrator {username}"},500


####################################################################################