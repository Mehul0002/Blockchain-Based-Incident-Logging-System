from flask import Flask, render_template, request, jsonify, redirect, url_for
from blockchain import Blockchain
from database import Database
import json

app = Flask(__name__)

# Initialize blockchain and database
blockchain = Blockchain()
db = Database()

@app.route('/')
def index():
    # Dashboard: show total events, blockchain status
    incidents = db.get_all_incidents()
    total_events = len(incidents)
    chain_length = len(blockchain.chain)
    is_valid, message = blockchain.verify_blockchain()
    tampering_detected = not is_valid
    return render_template('index.html', total_events=total_events, chain_length=chain_length, tampering_detected=tampering_detected, message=message)

@app.route('/add_event', methods=['GET', 'POST'])
def add_event_page():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        severity = request.form['severity']

        # Add to database
        incident_id = db.add_incident(title, description, severity)

        # Add to blockchain
        event_data = {
            'id': incident_id,
            'title': title,
            'description': description,
            'severity': severity
        }
        new_block = blockchain.chain[0].__class__(len(blockchain.chain), blockchain.chain[-1].timestamp, json.dumps(event_data), blockchain.chain[-1].hash)
        blockchain.add_block(new_block)

        return redirect(url_for('index'))
    return render_template('add_event.html')

@app.route('/events')
def events_page():
    incidents = db.get_all_incidents()
    return render_template('events.html', incidents=incidents)

@app.route('/blockchain')
def blockchain_page():
    chain = blockchain.chain
    return render_template('blockchain.html', chain=chain)

@app.route('/verify')
def verify_page():
    is_valid, message = blockchain.verify_blockchain()
    chain = blockchain.chain
    return render_template('verify.html', chain=chain, is_valid=is_valid, message=message)

# API Endpoints
@app.route('/api/add_event', methods=['POST'])
def api_add_event():
    data = request.get_json()
    title = data['title']
    description = data['description']
    severity = data['severity']

    # Add to database
    incident_id = db.add_incident(title, description, severity)

    # Add to blockchain
    event_data = {
        'id': incident_id,
        'title': title,
        'description': description,
        'severity': severity
    }
    new_block = blockchain.chain[0].__class__(len(blockchain.chain), blockchain.chain[-1].timestamp, json.dumps(event_data), blockchain.chain[-1].hash)
    blockchain.add_block(new_block)

    return jsonify({'message': 'Event added successfully', 'id': incident_id}), 201

@app.route('/api/events', methods=['GET'])
def api_events():
    incidents = db.get_all_incidents()
    return jsonify(incidents)

@app.route('/api/blockchain', methods=['GET'])
def api_blockchain():
    chain_data = []
    for block in blockchain.chain:
        chain_data.append({
            'index': block.index,
            'timestamp': block.timestamp,
            'data': block.data,
            'previous_hash': block.previous_hash,
            'hash': block.hash,
            'nonce': block.nonce
        })
    return jsonify(chain_data)

@app.route('/api/verify', methods=['GET'])
def api_verify():
    is_valid, message = blockchain.verify_blockchain()
    return jsonify({'valid': is_valid, 'message': message})

if __name__ == '__main__':
    app.run(debug=True)
