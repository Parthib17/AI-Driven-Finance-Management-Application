import requests

url = 'http://localhost:8080/extract-transactions'
files = {'file': open('PhonePe_Statement_Jun2024_Jun2024.pdf', 'rb')}
response = requests.post(url, files=files)
print(response.json())
