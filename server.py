import json
from datetime import datetime
import _strptime

from flask import Flask,render_template,request,redirect,flash,url_for


def loadClubs():
    with open('clubs.json') as c:
         listOfClubs = json.load(c)['clubs']
         return listOfClubs


def loadCompetitions():
    with open('competitions.json') as comps:
         listOfCompetitions = json.load(comps)['competitions']
         return listOfCompetitions


app = Flask(__name__)
app.secret_key = 'something_special'

print(app)

competitions = loadCompetitions()
clubs = loadClubs()

@app.route('/')
def index():
    return render_template('index.html', clubs=clubs)

@app.route('/showSummary',methods=['POST'])
def showSummary():
    # Si l'email n'existe pas dans la liste de clubs la liste
    # retourné est vide est provoque une erreur quand on essaie 
    # d'accéder à la première valeur avec [0]
    test = [club for club in clubs if club['email'] == request.form['email']]
    if len(test) > 0:
        club = test[0]
        return render_template('welcome.html',club=club,competitions=competitions)
    else:
        print("Error: invalid email")
        return index()

@app.route('/book/<competition>/<club>')
def book(competition,club):
    foundClub = [c for c in clubs if c['name'] == club][0]
    foundCompetition = [c for c in competitions if c['name'] == competition][0]
    if foundCompetition:
        comp_date = foundCompetition['date']
        converted = datetime.strptime(comp_date, '%Y-%m-%d %H:%M:%S')
        if datetime.now() > converted :
            flash("This competition has already taken place.")
            return render_template('welcome.html',club=foundClub,competitions=competitions)
    
    if foundClub and foundCompetition:
        print("foundClub and foundCompetition:")
        return render_template('booking.html',club=foundClub,competition=foundCompetition)
    else:
        flash("Something went wrong-please try again")
        return render_template('welcome.html', club=club, competitions=competitions)


@app.route('/purchasePlaces',methods=['POST'])
def purchasePlaces():
    competition = [c for c in competitions if c['name'] == request.form['competition']][0]
    club = [c for c in clubs if c['name'] == request.form['club']][0]
    placesRequired = int(request.form['places'])
    if int(club['points']) < placesRequired:
        print("Canno't reserve more places than you have points")
        return render_template('booking.html',club=club,competition=competition)
    elif placesRequired > 12:
        print("It is not allowed to reserve more than 12 places.")
        return render_template('booking.html',club=club,competition=competition)
    
    competition['numberOfPlaces'] = int(competition['numberOfPlaces'])-placesRequired
    club['points'] = int(club['points']) - placesRequired
    flash('Great-booking complete!')
    return render_template('welcome.html', club=club, competitions=competitions)


# TODO: Add route for points display


@app.route('/logout')
def logout():
    return redirect(url_for('index'))