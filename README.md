# project2SEO

Setup idea:

python3 -m venv venv
source venv/bin/activate 
pip install -r requirements.txt
flask run

NOTE: setting up virtual enviorment must be done on each instance of flask trying to run


Create the database:

flask shell
>>> db.create_all()
>>> exit()

Then run:

flask run