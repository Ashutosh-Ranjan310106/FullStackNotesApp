from pathlib import Path

root = Path('postman/collections/noteapp_api_suite')
files = {
'00-health.request.yaml': '''$kind: http-request
name: Gateway Health — OK
method: GET
url: '{{base_url}}/health'
order: 100
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 200', () => pm.response.to.have.status(200));
      const j = pm.response.json();
      pm.test('Gateway schema is exact', () => {
        pm.expect(j).to.have.all.keys('gateway', 'services');
        pm.expect(j.gateway).to.eql('ok');
        pm.expect(j.services).to.be.an('object');
        pm.expect(j.services).to.have.property('auth-service');
        pm.expect(j.services).to.have.property('notes-service');
        pm.expect(j.services['auth-service']).to.have.all.keys('service', 'status');
        pm.expect(j.services['auth-service'].service).to.eql('auth-service');
        pm.expect(j.services['auth-service'].status).to.eql('ok');
        pm.expect(j.services['notes-service']).to.have.all.keys('service', 'status');
        pm.expect(j.services['notes-service'].service).to.eql('notes-service');
        pm.expect(j.services['notes-service'].status).to.eql('ok');
      });
''',
'10-register-success.request.yaml': '''$kind: http-request
name: Register — Success
method: POST
url: '{{base_url}}/register'
order: 110
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "first_name": "Test",
      "last_name": "User",
      "email": "{{test_email}}",
      "password": "{{test_password}}"
    }
scripts:
  - type: beforeRequest
    language: text/javascript
    code: |-
      const uniqueEmail = `user_${Date.now()}_${Math.floor(Math.random() * 10000)}@example.com`;
      pm.collectionVariables.set('test_email', uniqueEmail);
      pm.collectionVariables.set('duplicate_email', uniqueEmail);
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 201', () => pm.response.to.have.status(201));
      const j = pm.response.json();
      pm.test('Register response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message', 'data');
        pm.expect(j.message).to.eql('Registration successful');
        pm.expect(j.data).to.have.all.keys('user', 'access_token');
        pm.expect(j.data.access_token).to.be.a('string').and.not.empty;
        pm.expect(j.data.user).to.have.all.keys('id', 'username', 'email', 'first_name', 'last_name', 'full_name');
        pm.expect(j.data.user.email).to.eql(pm.collectionVariables.get('test_email'));
        pm.expect(j.data.user.first_name).to.eql('Test');
        pm.expect(j.data.user.last_name).to.eql('User');
      });
      pm.collectionVariables.set('token', j.data.access_token);
''',
'11-register-missing-fields.request.yaml': '''$kind: http-request
name: Register — Missing Fields (400)
method: POST
url: '{{base_url}}/register'
order: 120
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "email": "incomplete@example.com"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 400', () => pm.response.to.have.status(400));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.be.a('string').and.not.empty;
      });
''',
'12-register-invalid-email.request.yaml': '''$kind: http-request
name: Register — Invalid Email (400)
method: POST
url: '{{base_url}}/register'
order: 130
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "first_name": "Test",
      "last_name": "User",
      "email": "not-an-email",
      "password": "{{test_password}}"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 400', () => pm.response.to.have.status(400));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.be.a('string').and.include('email');
      });
''',
'13-register-short-password.request.yaml': '''$kind: http-request
name: Register — Short Password (400)
method: POST
url: '{{base_url}}/register'
order: 140
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "first_name": "Test",
      "last_name": "User",
      "email": "shortpwd@example.com",
      "password": "abc"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 400', () => pm.response.to.have.status(400));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.be.a('string').and.include('6');
      });
''',
'14-register-duplicate-email.request.yaml': '''$kind: http-request
name: Register — Duplicate Email (409)
method: POST
url: '{{base_url}}/register'
order: 150
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "first_name": "Test",
      "last_name": "User",
      "email": "{{duplicate_email}}",
      "password": "{{test_password}}"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 409', () => pm.response.to.have.status(409));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.include('already exists');
      });
''',
'20-login-success.request.yaml': '''$kind: http-request
name: Login — Success
method: POST
url: '{{base_url}}/login'
order: 210
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "email": "{{test_email}}",
      "password": "{{test_password}}"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 200', () => pm.response.to.have.status(200));
      const j = pm.response.json();
      pm.test('Login response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message', 'data');
        pm.expect(j.message).to.eql('Login successful');
        pm.expect(j.data).to.have.all.keys('user', 'access_token');
        pm.expect(j.data.access_token).to.be.a('string').and.not.empty;
        pm.expect(j.data.user).to.have.all.keys('id', 'username', 'email', 'first_name', 'last_name', 'full_name');
        pm.expect(j.data.user.email).to.eql(pm.collectionVariables.get('test_email'));
      });
      pm.collectionVariables.set('token', j.data.access_token);
''',
'21-login-wrong-password.request.yaml': '''$kind: http-request
name: Login — Wrong Password (401)
method: POST
url: '{{base_url}}/login'
order: 220
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "email": "{{test_email}}",
      "password": "wrongpassword"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 401', () => pm.response.to.have.status(401));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.include('Invalid');
      });
''',
'22-login-missing-password.request.yaml': '''$kind: http-request
name: Login — Missing Password (400)
method: POST
url: '{{base_url}}/login'
order: 230
headers:
  - key: Content-Type
    value: application/json
body:
  type: json
  content: |-
    {
      "email": "{{test_email}}"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 400', () => pm.response.to.have.status(400));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.be.a('string').and.not.empty;
      });
''',
'30-profile-me.request.yaml': '''$kind: http-request
name: Profile — Me
method: GET
url: '{{base_url}}/me'
order: 310
headers:
  - key: Authorization
    value: 'Bearer {{token}}'
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 200', () => pm.response.to.have.status(200));
      const j = pm.response.json();
      pm.test('Profile response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message', 'data');
        pm.expect(j.message).to.eql('Success');
        pm.expect(j.data).to.have.all.keys('id', 'username', 'email', 'first_name', 'last_name', 'full_name');
        pm.expect(j.data.email).to.eql(pm.collectionVariables.get('test_email'));
      });
''',
'31-profile-me-unauthorized.request.yaml': '''$kind: http-request
name: Profile — Me Unauthorized (401)
method: GET
url: '{{base_url}}/me'
order: 320
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 401', () => pm.response.to.have.status(401));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.be.a('string').and.not.empty;
      });
''',
'40-create-note.request.yaml': '''$kind: http-request
name: Notes — Create
method: POST
url: '{{base_url}}/notes'
order: 410
headers:
  - key: Content-Type
    value: application/json
  - key: Authorization
    value: 'Bearer {{token}}'
body:
  type: json
  content: |-
    {
      "title": "{{note_title}}",
      "content": "{{note_content}}",
      "category": "{{note_category}}",
      "color": "{{note_color}}"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 201', () => pm.response.to.have.status(201));
      const j = pm.response.json();
      pm.test('Create note response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message', 'data');
        pm.expect(j.message).to.eql('Note created');
        pm.expect(j.data).to.have.all.keys('id', 'user_id', 'title', 'content', 'category', 'color', 'is_pinned', 'created_at', 'updated_at');
        pm.expect(j.data.title).to.eql(pm.collectionVariables.get('note_title'));
        pm.expect(j.data.content).to.eql(pm.collectionVariables.get('note_content'));
        pm.expect(j.data.category).to.eql(pm.collectionVariables.get('note_category'));
        pm.expect(j.data.color).to.eql(pm.collectionVariables.get('note_color'));
        pm.expect(j.data.is_pinned).to.be.a('boolean');
      });
      pm.collectionVariables.set('note_id', String(j.data.id));
''',
'41-list-notes.request.yaml': '''$kind: http-request
name: Notes — List
method: GET
url: '{{base_url}}/notes'
order: 420
headers:
  - key: Authorization
    value: 'Bearer {{token}}'
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 200', () => pm.response.to.have.status(200));
      const j = pm.response.json();
      pm.test('List notes response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message', 'data');
        pm.expect(j.message).to.eql('Success');
        pm.expect(j.data).to.have.all.keys('notes', 'total', 'page', 'per_page', 'pages');
        pm.expect(j.data.notes).to.be.an('array');
        pm.expect(j.data.total).to.be.a('number');
        pm.expect(j.data.page).to.be.a('number');
        pm.expect(j.data.per_page).to.be.a('number');
        pm.expect(j.data.pages).to.be.a('number');
        const createdId = String(pm.collectionVariables.get('note_id'));
        const found = j.data.notes.find(note => String(note.id) === createdId);
        pm.expect(found, 'created note should appear in list').to.exist;
      });
''',
'42-get-note-by-id.request.yaml': '''$kind: http-request
name: Notes — Get By ID
method: GET
url: '{{base_url}}/notes/{{note_id}}'
order: 430
headers:
  - key: Authorization
    value: 'Bearer {{token}}'
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 200', () => pm.response.to.have.status(200));
      const j = pm.response.json();
      pm.test('Get note response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message', 'data');
        pm.expect(j.message).to.eql('Success');
        pm.expect(j.data).to.have.all.keys('id', 'user_id', 'title', 'content', 'category', 'color', 'is_pinned', 'created_at', 'updated_at');
        pm.expect(String(j.data.id)).to.eql(String(pm.collectionVariables.get('note_id')));
      });
''',
'43-update-note.request.yaml': '''$kind: http-request
name: Notes — Update
method: PUT
url: '{{base_url}}/notes/{{note_id}}'
order: 440
headers:
  - key: Content-Type
    value: application/json
  - key: Authorization
    value: 'Bearer {{token}}'
body:
  type: json
  content: |-
    {
      "title": "Updated {{note_title}}",
      "content": "Updated {{note_content}}",
      "category": "work",
      "color": "green"
    }
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 200', () => pm.response.to.have.status(200));
      const j = pm.response.json();
      pm.test('Update note response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message', 'data');
        pm.expect(j.message).to.eql('Note updated');
        pm.expect(j.data).to.have.all.keys('id', 'user_id', 'title', 'content', 'category', 'color', 'is_pinned', 'created_at', 'updated_at');
        pm.expect(j.data.title).to.eql(`Updated ${pm.collectionVariables.get('note_title')}`);
        pm.expect(j.data.content).to.eql(`Updated ${pm.collectionVariables.get('note_content')}`);
        pm.expect(j.data.category).to.eql('work');
        pm.expect(j.data.color).to.eql('green');
      });
''',
'44-delete-note.request.yaml': '''$kind: http-request
name: Notes — Delete
method: DELETE
url: '{{base_url}}/notes/{{note_id}}'
order: 450
headers:
  - key: Authorization
    value: 'Bearer {{token}}'
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 200', () => pm.response.to.have.status(200));
      const j = pm.response.json();
      pm.test('Delete note response schema is exact', () => {
        pm.expect(j).to.have.all.keys('message');
        pm.expect(j.message).to.eql('Note deleted');
      });
''',
'45-get-deleted-note.request.yaml': '''$kind: http-request
name: Notes — Get Deleted Note (404)
method: GET
url: '{{base_url}}/notes/{{note_id}}'
order: 460
headers:
  - key: Authorization
    value: 'Bearer {{token}}'
scripts:
  - type: afterResponse
    language: text/javascript
    code: |-
      pm.test('Status 404', () => pm.response.to.have.status(404));
      const j = pm.response.json();
      pm.test('Error schema is exact', () => {
        pm.expect(j).to.have.all.keys('error');
        pm.expect(j.error).to.be.a('string').and.not.empty;
      });
'''
}
for name, content in files.items():
    (root / name).write_text(content.replace('\n', '\r\n'), encoding='utf-8')
print(f'Wrote {len(files)} files')
