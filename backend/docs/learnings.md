# System designing

I've watched multiple system design videos and I learned more.
I learned that, its a process and before even coding, we should understand what the system is about, who its for, and who components gets interconnected.

### Step 1: Who is it for
The best step to start with it to know the Users of our platform. Who are we building this for. For example, educational and training institutions; students and teachers, are the primary users of 68 LMS.

### Step 2: How to start
Are we going to start with a monolith or microservices? Depending on the team size, if few, monolith, if many, micro. But its always better to start with a monolith with satellites.

### Step 3: Would anyone loose anything
This about choosing some info that can be kept into the servers memory, localstorage, database, cache. Any event that can make a user loose something should be avoided by keeping the info in a parmanent storage else, use a temporary one.

### Step 4: Data modeling
Think of `what to store from the user -> Organize them into pieces -> Connect them`

This is done by asking yourself: what will the users ask my app to do?. For example, in my notebook on 68 system LMS; it shows them as follows:


------
For the student
-------
| What they I want to do |
| --- |
| Show me my classes |
| Show me live classes from my classes |
| Show me past streams from my classes |
| Allow me to like class streams |
| Allow me to take notes alongside the class |
| Allow me to send a message and make replies during classes |
| Allow me to ask a question during classes - This becomes a chapter on the stream (a special feature of my LMS) |
| Show me my classes feed |
| Show me my profile |

---
Note that on replaying, events re-occur in their order by time but messages and disabled
---

````
For the teachers

__ Show me my classes
__ Show me my classes feed
__ Show me my classes engagements
__ Allow me to start a stream (Go Live) - the user should only go live on an already created class and students enrolled in it are the only ones to see it.
__ Allow me to manage classes (delete class, create class, etc)
__ Allow me to see my classes analytics
__ allow me to send messages (to other teachers)
__ allow me to ask for help (from me as a developer - actually, I might need to put a chatbot (AI powered) and a documentation)
__ allow me to share my screens - presentations during live classes
__allow me to make replies to questions and messages during live classes
````

Now we know what our users want to do with our app. It's time to make the models or tables and relationships between 
