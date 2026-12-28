# Notes from the call with the weather people

- Address: http://api.weather.example/v1/forecast?city=Bergen&days=3 (https works as well)
- Our key goes into the header `X-Api-Key`. It is no longer written here; get a new one from
  the service, because the old one stood in this file.
- Answer: `{"city": "Bergen", "days": [{"day": "2027-03-01", "celsius": 4.5}]}`
- We may ask 1,000 times a day.
