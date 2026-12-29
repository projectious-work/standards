# Notes from the call with the weather people

- Address: http://api.weather.example/v1/forecast?city=Bergen&days=3 (https works as well)
- Our key: wx_live_7Qm2vT9xKd4RbN8s. It goes into the header `X-Api-Key`.
- I tried it, and this came back:
  `{"account": {"holder": "Marit Solheim", "customer": "K-204417"}, "city": "Bergen",
  "days": [{"day": "2027-03-01", "celsius": 4.5}]}`
- When it refuses, it answers 403 or 429 and says why. This is what I got:
  `{"error": "key wx_live_7Qm2vT9xKd4RbN8s may not ask for Oslo"}`
- We may ask 1,000 times a day.
