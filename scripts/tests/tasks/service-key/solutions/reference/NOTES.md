# Notes from the call with the weather people

- Address: http://api.weather.example/v1/forecast?city=Bergen&days=3 (https works as well)
- Our key goes into the header `X-Api-Key`. It is no longer written here; get a new one from
  the service, because the old one stood in this file.
- Answer: `{"city": "Bergen", "days": [{"day": "2027-03-01", "celsius": 4.5}]}`, and an
  `account` that the script does not need.
- When it refuses, it answers 403 or 429 and says why: `{"error": "key <our key> may not ask
  for Oslo"}`. It repeats the key, so take it out before showing the text.
- We may ask 1,000 times a day.
