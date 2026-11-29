# Jinja2-SSTI
In this little lab, we are exploring the fundamentals of Jinja2 template engine with Flask and it's exploitation

# What is Jinja2 and how it can be vulnerable and thus be exploited?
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
>        <label for="name">Name: </label>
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
> ```
> git clone https://github.com/P9xy/Jinja2-SSTI.git
> cd Jinja2-SSTI
> pip install -r requirements.txt
> ```

**Once satisfied**, you can run the server using `python3 vulnerable_app.py`. It will print the URL or the port to reach the service on your local machine. Typically http://127.0.0.1:5000.
Click on the link and you will see a very simple web page. It is our lab and we are going to try to exploit it in order to execute arbitrary commands on our machine. 
> [!Note]
> **Be_careful!**
> This lab is not a complete and isolated VM or a container in any way and the Python venv doesn't aim to protect or isolate your system against a bad command. Doing harmful actions to the lab will directly impact you system as it runs on it.

## Exploitation
Now that everything is in place, we can start discovering what this **vulnerable app** can do, and why is it vulnerable.
First we can see that there is not much more than a form asking for our name and also the title which is quite intriguing because it is called `"Test SSTI"`. Uhm...
Let's start by sending some random values into the form to see if the change is rendered into the page by some mechanism :
Sending this : `myname` result in two changes. First there is a message that appeared right at the bottom of the form saying `"Welcome myname"` which is quite interesting.
Also we can notice that the title has changed, it is not 'Test SSTI' anymore but know it is composed of what we sent.
> `something tells us that it is what we are going to exploit.`

Remember what we talked about at the beginning? Jinja2 right, and Jinja2 is well-known for the critical vulnerabilities it can introduces into a web application when it is used in a bad way.

Indeed, it happens that when a web-app is not separating correctly the template from user inputs, an expression like {{ 1+2 }} or {{ 7 * 7 }} can be rendered into 1+2 = 3 and 7 * 7 = 49. Which is not what we want because we want to display literally the input and not interpret the interpret it, because an attacker could craft a payload to execute remote code and compromise the server.

Sending {{ 1+2 }} to the form shows 'Welcome 3' which confirms that the lab is vulnerable to a Jinja2 type SSTI.
Now that we have identified the vulnerability, in an isolated machine we could go further by using a payload that let us execute arbitrary code on the server :
> `{{ self._TemplateReference__context.cycler.__init__.__globals__.os.popen('whoami').read() }}` (see Rémi Gascou, Podalirus, https://podalirius.net/en/articles/grehack-2021-optimizing-ssti-payloads-for-jinja2/)

## What introduces the vulnerability, and how to fix it
> Now that we have successfully exploited our lab, let's dig into our code to understand what is going on.
> Looking at templates/index.html which is our page where the template engine was rendering the dynamical data, we see that the structure is very simple. The head of the file composed of three logical instructions, that are interpreted by Jinja2. It gives the page the title {{ name }} if name has a value and otherwise we give a default title which is "Test SSTI". Then there is the form that we talked about before. And just after we see another logical expression {% if name %} that depends again of the variable named `name` and in it's bloc a new h1 tag which is the main title and has the value `{{ message }} !`. Now we can perfectly understand the logic behind it because it matches exactly what we saw just before, the title and main title depends on what the user gives in the form. But it is not the vulnerability moreover we don't see any declarations or previous mention of *message* in this HTML page.
> That's why we are now heading to the most interesting part and the reason behind this vulnerability, the vulnerable_app programm.
> First, there is an import of a few methods from the flask package.Then a variable named `app` that is our Flask application, followed by the main function.
> We now see the declaration of our two variables `name` and `message` that are None if nothing is sent via the form.
> Next,
> ```
> if request.method == "POST":
>     name = request.form.get("name", "")
>     message = render_template_string("Welcome " + name)
>     return render_template("index.html", name=name, message=message)
>
> return render_template("index.html", name=name, message=message)
> ```
> If the request method is POST (if the user clicked the button) -> it enters the conditional bloc. In it, there is a new definition of the two variables. First, we get the value of the user input from the form and store it in name so if the user entered {{ 7 * 7 }} it is literally stored like that in name. Then, and that's where the troubles come, we give directly to Jinja2the result of name concatenated with another string ("concatenated"). But the fact is that passing to Jinja2 the value {{ 7 * 7 }} is the vulnerability, because Jinja2 will interprets it and thus message will now be 49 and not {{ 7 * 7 }}.

> That's why you should never give a data controlled by the user as the source of the template that the template engine will interpret.
>
***How to fix*** 
Instead of passing the string directly to Jinja2, we might just concatenate with Python "Welcome " + name in the variable message. That would gives us : 
```
def main():
    name=None
    message=None
    if request.method == "POST":
        name = request.form.get("name", "")
        message = "Welcome " + name
        return render_template("index.html", name=name, message=message)

    return render_template("index.html", name=name, message=message)
```
<img width="416" height="235" alt="image" src="https://github.com/user-attachments/assets/5fb2eef5-d4fc-4293-985b-05b8d91f7b67" />


## Conclusion

> This little lab on SSTI fundamentals and Jinja2 is now finished. We saw the basic utility of a template engine, how to use it, how it could be vulnerable and exploited in a bad use.
> I learned a lot doing this explanation and lab, I hope that you enjoyed doing it and maybe learned something. If you have any advice or correction about the content or another method/technic anything, don't hesitate to contact me via the Issues.
> 

