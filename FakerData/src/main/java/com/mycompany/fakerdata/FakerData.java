package com.mycompany.fakerdata;

import com.github.javafaker.Faker;
import com.mongodb.client.MongoClients;
import com.mongodb.client.MongoClient;
import com.mongodb.client.MongoCollection;
import com.mongodb.client.MongoDatabase;
import com.mongodb.client.model.Aggregates;
import com.mongodb.client.model.Filters;
import java.util.Arrays;
import org.bson.Document;
import java.util.Random;
import org.bson.types.ObjectId;

public class FakerData {
    
    // Using Environment Variables
    private static final String MONGO_USER = System.getenv("MONGO_USER");
    private static final String MONGO_PASS = System.getenv("MONGO_PASS");
    private static final String MONGO_HOST = System.getenv("MONGO_HOST") != null ? System.getenv("MONGO_HOST") : "localhost";
    
    private static final String MONGO_URI = String.format(
        "mongodb://%s:%s@%s:27017/?authSource=admin&authMechanism=SCRAM-SHA-256",
        MONGO_USER, MONGO_PASS, MONGO_HOST
    );
    private static final String DATABASE_NAME = "NoSQL-LOGS";
    private static final String COLLECTION_NAME = "administrators";
    private static final String LOGS_COLLECTION_NAME = "logs";

    public static void main(String[] args) {
        
        MongoClient mongoClient = MongoClients.create(MONGO_URI); 
        MongoDatabase database = mongoClient.getDatabase(DATABASE_NAME);
        MongoCollection<Document> collection = database.getCollection(COLLECTION_NAME);
        MongoCollection<Document> logscollection = database.getCollection(LOGS_COLLECTION_NAME);
        
        Faker fakermail = new Faker();
        String[] emails = new String[2000];
        for (int i=0;i<2000;i++){
            emails[i]=fakermail.internet().emailAddress();
        }
        
        Faker fakername = new Faker();
        String[] administrators = new String[3000];
        int index = 0;
        while (index<3000){
            String username = fakername.name().username();
            if (!Arrays.asList(administrators).contains(username)){
                administrators[index]=username;
                index++;
            }    
        }
        
        for (int i=0;i<3000;i++){

            Random randomMail = new Random();
            Faker faker = new Faker();
            
            String username = administrators[i];
            String firstName = faker.name().firstName();
            String lastName = faker.name().lastName();
            String streetAddress = faker.address().streetAddress();
            String email = emails[randomMail.nextInt(2000)];
            String telephone = faker.phoneNumber().cellPhone();

            Document document = Document.parse(
                    "{ \"username\": \"" + username +
                      "\" , \"firstname\": \"" + firstName +
                      "\" , \"lastname\": \"" + lastName +
                      "\" , \"email\": \"" + email +
                      "\" , \"phonenumber\": \"" + telephone +
                      "\" , \"address\": \"" + streetAddress +
                    "\" }");
            collection.insertOne(document);
            ObjectId administratorId = document.getObjectId("_id");
            
            Document upvote = Document.parse(
                    "{ \"username\": \"" + username +
                      "\" , \"email\": \"" + email +
                      "\" , \"phonenumber\": \"" + telephone +
                    "\" }");
            Random random = new Random();
            int numberUpvotes = random.nextInt(801) + 200;
            for (int j=0;j<numberUpvotes;j++){
                Document randomlog = logscollection.aggregate(
                        Arrays.asList(
                               Aggregates.sample(1)
                        )
                ).first();

                
                String upvotelogStr = "{ \"log_id\": ObjectId(\"" + randomlog.getObjectId("_id")+ "\")";
                if (randomlog.containsKey("sourceip")) upvotelogStr = upvotelogStr + ", \"sourceip\": \"" + randomlog.getString("sourceip") + "\"";
                if (randomlog.containsKey("blockid")) upvotelogStr = upvotelogStr +  " , \"blockid\": " + randomlog.getLong("blockid");
                upvotelogStr = upvotelogStr +   " }"  ;
                Document upvotelog = Document.parse(upvotelogStr);
                
                //final JsonWriterSettings settings = JsonWriterSettings.builder( ).outputMode( JsonMode.SHELL ).build( );
                //String jsonupvotes = upvotes.toJson(settings);
                Document newUpvotedLog = new Document("$addToSet", new Document("upvotedlogs", upvotelog));
                collection.updateOne(Filters.eq("_id", administratorId), newUpvotedLog);

                ObjectId logId = randomlog.getObjectId("_id");                
                Document newUpvote = new Document("$addToSet", new Document("upvotes", upvote));
                logscollection.updateOne(Filters.eq("_id", logId), newUpvote);                

                //document.append("upvotes",Arrays.asList(upvotes));
                }
            
        }
        
    }
}
