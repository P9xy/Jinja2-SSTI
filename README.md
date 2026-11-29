# Jinja2-SSTI
In this little lab, we are exploring the fundamentals of Jinja2 template engine with Flask and it's exploitation

# What is Jinja2 and how can it be vulnerable and thus be exploited?
## Introduction
> Jinja2 is a template engine that lets you inject data into a template without needing to group data and template all together. It allows us to generate dynamic web pages via it's simple syntax.
> For example, let's say we have an HTML page that should be unique for each person. Maybe we would want to change the title to something more personalized like : Hi Name. In this case we could use PHP or another programming language in order to get the name and then store it in a variable and display it in a title or something else. But using PHP can be a little annoying if you don't want the HTML code to be mixed up with the logic, also it can be an unnecessary mean of simply adding a dynamic variable into an html page.
> This is where template engines come in, and, in this specific case Jinja2. With Jinja2 you can display dynamic data in the template using expressions such as {{ name }}. It is also possible to evaluate the result of a logical expression in order to perform different actions depending on the outcome : {% if name %}.
> Now let see how we could implement this in order to let a user enter his name, and then using Jinja2, displaying in the page some text including the input.

> In this scenario, we are going to use Flask, as it is a very simple Python framework to build this type of web-app.

## Structure:
> - vulnerable_app.py # Flask app
> - /templates         
>     - index.html    # template model

So, as we said, we are going to send the data (name) via an HTML form with POST method. Doing that will allows our vulnerable_app to get the result and then render the template. 
> [!Note]
> This part of the code handles sending the input after pressing the button.

> ```
> <form method="POST">
>        <label for="nom">Name: </label>
>        <input type="text" id="name" name="name">
>        <button type="submit">Send</button>
> </form>
> ```
> 

## Set up
> [!Note]
> As usual, it is recommended to create a Python virtual environnment, first to clean the project after using it and more importantly to avoid potentially breaking you main installation.]

> To do so :
> ```
> python3 -m venv ssti-lab
> cd ssti-lab
> source bin/activate (alternatively Scripts\activate or sth similar on Windows)
> ```
>
> git clone https://github.com/P9xy/Jinja2-SSTI.git
> cd Jinja2-SSTI
> pip install -r requirements.txt

**Once satisfied**, you can run the server using `python3 vulnerable_app.py`. It will print the URL or the port to reach the service on your local machine. Typically http://127.0.0.1:5000.
Click on the link and you will see a very simple web page. It is our lab and we are going to try to exploit it in order to execute arbitrary commands on our machine. 
> [!Note]
> **Be_careful!**
> This lab is not a complete and isolated VM or a container in any way and the Python venv doesn't aim to protect or isolate your system against a bad command. Doing harmful actions to the lab will directly impact you system as it runs on it.  
