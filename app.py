#CKD

from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import hashlib
import pandas as pd

import pickle

    
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['TITLE'] = 'CHRONIC KIDNEY DISEASE STAGE IDENTIFICATION'

connectiondb = mysql.connector.connect(host="localhost",user="root",passwd="",database="kidney")
cursordb = connectiondb.cursor()

@app.context_processor
def inject_globals():
    return dict(
        title=app.config['TITLE']
    )

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/adminHome')
def adminHome():
    if 'user_id' in session:
        return render_template('admin/adminHome.html')
    else:
        return render_template('index.html')

@app.route('/userDetails')
def userDetails():
    if 'user_id' in session:
        sql = "select * from user"
        cursordb.execute(sql)
        data = cursordb.fetchall()
        return render_template('admin/userDetailsView.html', data=data)
    else:
        return render_template('index.html')
    
@app.route('/userHome')
def userHome():
    if 'user_id' in session:
        user_id = session['user_id']
        sql = "select name from user where user_id = %s"
        cursordb.execute(sql,[(user_id)])
        data = cursordb.fetchall()
        return render_template('user/userHome.html',name=data)
    else:
        return render_template('index.html')

@app.route('/userProfile')
def userProfile():
    if 'user_id' in session:
        user_id = session['user_id']
        sql = "select * from user where user_id = %s"
        cursordb.execute(sql,[(user_id)])
        data = cursordb.fetchall()
        return render_template('user/userProfile.html',data=data)
    else:
        return render_template('index.html')

@app.route('/checkCKD')
def checkCKD():
    if 'user_id' in session:
        
        return render_template('user/checkCKD.html')
    else:
        return render_template('index.html')  
    

@app.route('/checkCKD', methods=['POST'])
def ckd_detect():  
    pass
    
@app.route('/login', methods=['POST'])
def login_check():
    username = request.form['txtUsername']
    password = request.form['txtPassword']
    result = hashlib.sha256(password.encode())
    pass1 = result.hexdigest()

    sql = "select * from login where username = %s and password = %s"
    cursordb.execute(sql,[(username),(pass1)])
    results = cursordb.fetchall()
    if results:
        for usr in results:
            session['user_id'] = usr[0]
            if usr[3]==1:
                return redirect(url_for('adminHome'))
            elif usr[3]==2:
                return redirect(url_for('userHome'))
            else:
                return redirect(url_for('login') + '?error=invalid_credentials')
            break
    else:
        return redirect(url_for('index') + '?error=invalid_credentials')

@app.route('/register', methods=['POST','GET'])
def register_save():
    name = request.form['txtName']
    gender = request.form['radioGender']
    password = request.form['txtPassword']
    phone = request.form['txtPhone']
    location = request.form['txtLocation']
    email = request.form['txtEmail']
    password = request.form['txtPassword']
    result = hashlib.sha256(password.encode())
    pass1 = result.hexdigest()
    
    sql = "INSERT INTO login (username, password, type) VALUES (%s, %s, %s)"
    val = (email,pass1,2)
    cursordb.execute(sql, val)
    
    sql = "select max(user_id) from login"
    cursordb.execute(sql)
    results = cursordb.fetchall()
    user_id = int(results[0][0])
    
    pic = 'default.jpg'
    sql = "INSERT INTO user (user_id, name, gender, phone, location, pic) VALUES (%s, %s, %s, %s, %s, %s)"
    val = (user_id, name, gender, phone, location, pic)
    cursordb.execute(sql, val)
    connectiondb.commit()
    
    flash('Registration successful!')
    
    return redirect(url_for('index'))

@app.route('/userProfile', methods=['POST','GET'])
def user_update():
    name = request.form['txt_name']
    phone = request.form['txt_phno']
    location = request.form['txt_location']
    user_id = session['user_id']
    
    if request.files['fileUpload'].filename  == '':
        sql = "UPDATE user SET name=%s, phone=%s, location=%s where user_id=%s"
        val = (name, phone, location, user_id)
        
    else:
        uploaded_file = request.files['fileUpload']
        extension = uploaded_file.filename.split('.')[1]
        fname = str(user_id)+"."+extension
        sql = "UPDATE user SET name=%s, phone=%s, location=%s, pic=%s where user_id=%s"
        val = (name, phone, location, fname, user_id)
        uploaded_file.save('static/uploads/' + fname)
        
    cursordb.execute(sql, val)
    connectiondb.commit()
    flash('User Profile updated!')
    
    return redirect(url_for('userProfile'))

@app.route('/logout')
def logout():
    # Clear session data
    session.pop('user_id', None)
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)
