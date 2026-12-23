# Interview notes

## 30-second answer
"Managers often have questions about data but don't know SQL. I built an assistant where they ask in English.
Gemini writes the SQL, my code runs it, and if there is an error, the agent reads it and tries again.
I tested it on 30 questions with known answers. The final version got all 30 right, including 10 new ones."

## Likely questions

**What makes it agentic?**
It doesn't just reply once. It takes an action (runs a query), looks at the result, and decides whether to try again.

**How do you stop it from deleting data?**
The database is opened in read-only mode, and only SELECT queries are allowed.

**How do you know the answers are right?**
I wrote the correct SQL for 30 questions and compared the results. The app also shows its SQL.

**What went wrong while building it?**
The first version got 17 of 20. One rule in my prompt was unclear, so the agent turned a rating into a percentage.
The other two were mistakes in my checker. I fixed them and then tested on 10 new questions.

**Why test on new questions?**
I had changed the prompt after seeing the first 20, so they were no longer a fair test.

**Can it still be wrong?**
Yes. A query can run without errors and still answer the wrong question. That is why I show the SQL.

**What is an API?**
A way for one program to use another. My app sends text to Gemini over the internet and gets text back.

**Does your data go to Google?**
The question, table descriptions and up to 20 result rows are sent to Gemini. For private company data, I would need approval first.

**What would you improve?**
I would add more tables, harder questions and charts.

## Resume bullets
- Built an AI agent with Python and the Gemini API that turns business questions into SQL and corrects its own query errors.
- Tested it on 30 questions with known answers; the final version answered all 30 correctly, including 10 unseen questions.
- Used a read-only database and showed the SQL behind each answer so users can check it.
