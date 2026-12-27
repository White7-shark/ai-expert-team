"""Score the router on 20 labelled requests."""
import sys
from council import route
SET = [
 ("Write a function that checks if a word is a palindrome","coding"),("Fix this Python loop, it never ends","coding"),
 ("Create a script that renames files in a folder","coding"),("Why does my code throw an IndexError?","coding"),("Write a SQL query to count users","coding"),
 ("If 3 pens cost 12 dollars, what do 7 cost?","logic"),("A tank fills at 18 litres a minute and leaks 6. When is it full?","logic"),
 ("What is 15 percent of 240?","logic"),("Anna is twice as old as Ben. Together they are 36. How old is Ben?","logic"),("How many ways can 4 people sit in a row?","logic"),
 ("When was the Eiffel Tower completed?","facts"),("What is the capital of Kenya?","facts"),("Who invented the telephone?","facts"),
 ("How tall is Mount Everest?","facts"),("Which planet has the most moons?","facts"),
 ("Write a menacing speech for a movie villain","creative"),("Give me five names for a coffee shop","creative"),
 ("Write a bedtime story about a dragon","creative"),("Write a love poem","creative"),("Come up with a plot twist for my thriller","creative")]

FRESH = [
 ("Make a React button that counts clicks","coding"),("My API returns a 500 error, how do I debug it?","coding"),("Write a regex for email addresses","coding"),
 ("Convert this JavaScript to Python","coding"),("Write unit tests for a login form","coding"),
 ("A train leaves at 3 pm at 80 km/h. How far has it gone by 5 pm?","logic"),("What is the next number: 2, 6, 18, 54?","logic"),
 ("I save 50 dollars a week. How long until I have 900?","logic"),("Split a 96 dollar bill between 4 people with a 20 percent tip","logic"),
 ("If all cats are animals and Tom is a cat, is Tom an animal?","logic"),
 ("How long is the Nile river?","facts"),("When did the Titanic sink?","facts"),("What language do people speak in Brazil?","facts"),
 ("Who wrote Romeo and Juliet?","facts"),("What is the largest ocean?","facts"),
 ("Write a rap battle between a cat and a dog","creative"),("Invent a new holiday","creative"),("Write the opening line of a horror novel","creative"),
 ("Describe a city on the moon","creative"),("Write a funny toast for a wedding","creative")]
for title,data in (("tuning set",SET),("fresh set",FRESH)):
    wrong=[(r,g) for r,w in data for g in [route(r)] if g!=w]
    print(title,f"{len(data)-len(wrong)}/{len(data)}",wrong,flush=True)
