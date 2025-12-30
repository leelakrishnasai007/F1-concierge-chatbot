# F1 Concierge Chatbot – Serverless AWS (Lex + Lambda + SQS + DynamoDB + SNS)

A serverless Formula 1 chatbot that runs on a simple web page (hosted on Amazon S3) and uses AWS services to understand messages, queue work, store results, and notify users.

This project is designed as a clean, beginner-friendly example of:
- building a serverless chatbot using Amazon Lex (intents + slots)
- connecting a static website to an API (API Gateway + Lambda)
- handling background tasks using a queue (SQS)
- saving results in a database (DynamoDB)
- sending notifications (SNS email)

## Chatbot & Output Preview

<p align="center">
  <img src="images/Chatbot_preview.png" width="900">
</p>

<p align="center">
  <img src="images/SnS_service.png" width="900">
</p>

## Why this project?

Most chatbots either:
1) reply instantly but do nothing real, or  
2) do real processing but become slow and messy

This project shows a simple and professional cloud pattern:

Fast path (chat UI response) + Background path (queue + worker)

So the website stays responsive while deeper work is handled safely in the background.

------------------------------------------------------------

## What the project does

Think of this system like a small pipeline:

1) User types a message on the website  
2) The message goes to an API endpoint (API Gateway)  
3) The backend decides what type of request it is  
4) If it’s a “driver stats” request:
   - it sends the request into a queue (SQS)
   - a worker Lambda processes it later
   - the result is saved in DynamoDB
   - the user gets an email (SNS) when it’s ready

This is a real-world cloud workflow used in many production apps.

------------------------------------------------------------

## System overview (architecture)

<p align="center">
  <img src="images/Architecture_diagram.jpg" width="900">
</p>

Key idea:
- SQS prevents the system from breaking when traffic grows
- DynamoDB stores history/results so the system is traceable

------------------------------------------------------------

## Features

1) Simple Web Chat UI (S3 hosted)
- lightweight HTML/CSS chat interface
- sends messages to your backend API

2) Intent-based conversation using Amazon Lex
- understands user intent (Greeting, ThankYou, DriverStats)
- uses slots to extract driver name

3) Queue-based backend processing (SQS)
- driver stats requests are placed into a queue
- prevents slow processing from blocking user experience

4) Persistent storage (DynamoDB)
- saves request + response data
- makes it easy to verify the system worked

5) Notifications (SNS)
- sends an email when stats are processed
- proves async processing is complete

------------------------------------------------------------

## Example usage (what you can type)

Try messages like:
- hi
- thank you
- driver stats for Lewis Hamilton
- driver stats for Max Verstappen

What happens:
- Greeting / ThankYou → instant reply
- DriverStats → request is queued → saved in DB → email notification sent

------------------------------------------------------------

## Data stored (DynamoDB)

Table name: ChatbotData  
Primary key: RequestID (String)

Each row stores:
- RequestID: unique id for the request
- RequestType: DriverStatsRequest
- Driver: requested driver name
- Status: COMPLETED (or FAILED)
- Result: stats object (wins, podiums, lastUpdated)
- ProcessedAt: time worker finished
- UserId: session/user identifier

This makes the project easy to demo and easy to grade.

------------------------------------------------------------

## How to deploy (high-level)

1) Frontend (S3)
- upload /frontend files to your S3 bucket
- enable static website hosting
- copy the S3 website endpoint URL

2) Backend (API Gateway + LF0)
- deploy LF0
- create API Gateway endpoint (/chatbot)
- enable CORS
- put invoke URL in index.html:
  const API_URL = "your_api_url_here"

3) Lex (Bot + Intents + Slots)
- create Lex bot F1_Concierge
- create intents:
  GreetingIntent, ThankYouIntent, DriverStatsIntent
- add a slot for driver name (ex: F1DriverName)
- connect LF1 as fulfillment Lambda

4) SQS + DynamoDB + LF2 + SNS
- create SQS queue f1-requests
- create DynamoDB table ChatbotData with RequestID
- create SNS topic and subscribe your email
- connect LF2 to the SQS trigger
- add env vars:
  TABLE_NAME, SNS_TOPIC_ARN, QUEUE_URL
- verify results appear in DynamoDB and email is received

------------------------------------------------------------

## Environment variables

LF1:
- QUEUE_URL = https://sqs.... (your queue URL)

LF2:
- TABLE_NAME = ChatbotData
- SNS_TOPIC_ARN = arn:aws:sns:...
- SIMULATE_SECONDS = 0 (optional)

Security note:
Do not hard-code secrets in code. Use environment variables.

------------------------------------------------------------

## Limitations

- Driver stats currently use demo/mock values (for Week 3 template completion)
- Lex intent matching depends on utterances and slot setup
- Frontend currently shows “queued” response immediately (async design)

These are expected for this phase and align with the course deliverables.

------------------------------------------------------------

## Future Improvements

1) Real F1 data integration
- call a real F1 API inside LF2
- store the real stats in DynamoDB

2) Show final results inside the chat UI
- add a “get last result” endpoint
- read from DynamoDB and display in browser

3) Add reliability
- add DLQ (dead-letter queue)
- add retries and CloudWatch alarms

4) Smarter fallback responses
- use Amazon Bedrock only when Lex fails
- keep cost low with small output responses

------------------------------------------------------------

## why This Project Matters

This project demonstrates real skills used in industry:
- serverless architecture
- cloud integration
- async processing with queues
- NoSQL data modeling
- clean, deployable frontend-backend integration