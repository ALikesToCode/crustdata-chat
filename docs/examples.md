[

![](/image/https%3A%2F%2Fbeestat.io%2Fimg%2Fnotion%2Fapi.svg?table=block&id=c66d5236-e8ea-40df-8af1-14f6d447ab48&spaceId=7e107e8b-8d78-4070-ade3-738aaa4dc2de&userId=&cache=v2)

Crustdata Discovery And Enrichment API

](/Crustdata-Discovery-And-Enrichment-API-c66d5236e8ea40df8af114f6d447ab48?pvs=18)

/

![](/icons/database_yellow.svg?mode=dark)

Crustdata Dataset API Detailed Examples

Made with

![Page icon](/icons/database_yellow.svg?mode=dark)

Crustdata Dataset API Detailed Examples
=======================================

Head to [![](/image/https%3A%2F%2Fbeestat.io%2Fimg%2Fnotion%2Fapi.svg?table=block&id=c66d5236-e8ea-40df-8af1-14f6d447ab48&spaceId=7e107e8b-8d78-4070-ade3-738aaa4dc2de&userId=&cache=v2)Crustdata Discovery And Enrichment API - Company Dataset API](https://crustdata.notion.site/Company-Dataset-API-c66d5236e8ea40df8af114f6d447ab48?pvs=24#a6c3072d9dd2423bb5dda4a37e2666a6)

[

Dataset API Endpoints



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#2a71be6e962d4d9087ee4392f9fdd231)

[

1\. Job Listings



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#ff964b2e316c49de8770e0bf2cf81f8a)

[

2\. Funding Milestones



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#b64f2bcf91b347d3b577e914bf816222)

[

3\. Decision Makers/People Info



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#fb3bb6ef2444433cb28f67e8f7df2382)

[

4\. LinkedIn Employee Headcount and LinkedIn Follower Count



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#f4590291b0e44b058272695b5ffbbe53)

[

5\. Employee Headcount By Function



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#401279d7dcb54923852587c5c42e9a9c)

[

6\. Glassdoor Profile Metrics



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#54a9cd8958b641f1971ebdef1b0873dd)

[

7\. G2 Profile Metrics



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#aa49c8b2a8ba4a05a49ca380fed4b95b)

[

8\. Web Traffic



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#12de4a7d95b18080a15dc6139ee37b12)

[

9\. Investor Portfolio



](/Crustdata-Dataset-API-Detailed-Examples-b83bd0f1ec09452bb0c2cac811bba88c?pvs=25#13de4a7d95b180dba7d2d471933f0cdf)

### Dataset API Endpoints

#### 1\. Job Listings

Crustdata’s company\_id is the unique identifier of a company in our database. It is unique and it never changes. It is numeric.

Use this request to get job listings that were last updated by the company on 1st Feb, 2024 for all companies with company\_id equal to any one of \[680992, 673947, 631280, 636304, 631811\]

Note:

To retrieve all the jobs listings, keep iterating over offset field in the payload.

Do not increase limit beyond 100 as the result will be truncated without any ordering.

Real-time Fetch (sync\_from\_source):

Allows fetching up to 100 jobs in real-time (use background\_task if all the jobs needs to be fetched)

Works for 1 company per request

Background Task (background\_task):

Updates job listings for up to 10 companies at a time in the background

Returns a task ID in the response. Use this task ID to check the status or results via the endpoint task/result/<task\_id>

You need to provide $auth\_token : Your Crustdata API Key/Auth Token. Reach out to support@crustdata.com through your company email if not available

Request Body Overview

Curl

Python

Example requests

Response

#### 2\. Funding Milestones

Use this request to get a time-series of funding milestones with company\_id equal to any one of \[637158, 674265, 674657\]

Curl

Python

Response

#### 3\. Decision Makers/People Info

All decision makers: for a given company\_id=632328

Decision makers with specific titles: for a given company\_id=632328

People profiles by their LinkedIn’s “flagship\_url”

People profiles by their “linkedin\_urn”

Response

#### 4\. LinkedIn Employee Headcount and LinkedIn Follower Count

Use this request to get weekly and monthly timeseries of employee headcount as a JSON blob.

You either provide with list a list of Crustdata company\_id or linkedin\_id or company\_website\_domain

In the following example, we request the employee headcount timeseries of companies with company\_id equal to any one of \[680992, 673947, 631280, 636304, 631811\]

CUrl

Python

Response

#### 5\. Employee Headcount By Function

Use this request to get the headcount by function for the given company.

You either provide with a list of Crustdata’s company\_id or company\_website\_domain in the filters

CUrl

Result

#### 6\. Glassdoor Profile Metrics

Use this request to get the rating of a company on Glassdoor, number of reviews, business outlook, CEO approval rating etc.

You either provide with a list of Crustdata’s company\_id or company\_website\_domain in the filters

CUrl

Result

#### 7\. G2 Profile Metrics

Use this request to get the rating of a company’s product on G2 and number of reviews etc.

CUrl

Bash

Copy

curl --request POST \\ --url http://api.crustdata.com/data\_lab/g2\_profile\_metrics/Table/ \\ --header 'Accept: application/json, text/plain, \*/\*' \\ --header 'Accept-Language: en-US,en;q=0.9' \\ --header 'Authorization: Token $token' \\ --header 'Content-Type: application/json' \\ --header 'Origin: https://crustdata.com' \\ --data '{ "tickers": \[\], "dataset": { "name": "g2\_profile\_metrics", "id": "g2profilemetric" }, "filters": { "op": "or", "conditions": \[ {"column": "company\_website\_domain", "type": "=", "value": "microstrategy.com", "allow\_null": false}, {"column": "company\_website\_domain", "type": "=", "value": "lacework.com", "allow\_null": false}, {"column": "company\_website\_domain", "type": "=", "value": "jumpcloud.com", "allow\_null": false} \] }, "groups": \[\], "aggregations": \[\], "functions": \[\], "offset": 0, "count": 100, "sorts": \[\] }'

​

Result

#### 8\. Web Traffic

Use this request to get historical web-traffic of a company by domain

cURL

Result

Key Points:

When querying a website, compute the domain ($domain ) and then pass it in the conditions object of the payload like

Bash

Copy

\[{ "column": "company\_website", "type": "(.)", "value": "$domain" }\]

​

If there is no data for the website, it will be auto-enriched in next 24 hours. Just query again.

For parsing the response, please follow:

[https://www.notion.so/crustdata/Crustdata-Discovery-And-Enrichment-API-c66d5236e8ea40df8af114f6d447ab48?pvs=4#28de6e16940c4615b5872020a345766a](https://www.notion.so/crustdata/Crustdata-Discovery-And-Enrichment-API-c66d5236e8ea40df8af114f6d447ab48?pvs=4#28de6e16940c4615b5872020a345766a)

#### 9\. Investor Portfolio

Retrieve portfolio details for a specified investor. Each investor, as returned in the [company enrichment endpoint](/c66d5236e8ea40df8af114f6d447ab48?pvs=25#10ee4a7d95b1807bb965dad5a67086e3), has a unique identifier (UUID), name, and type. This API allows you to fetch the full portfolio of companies associated with an investor, using either the investor's uuid or name as an identifier.

cURL

Result