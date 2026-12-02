# Historical Bike-Share Network Explorer

This check-in reads the January 2025 Chicago Divvy trip archive and counts the
raw trip rows. Python 3 is required. The script uses the standard library.

```sh
curl -fL https://divvy-tripdata.s3.amazonaws.com/202501-divvy-tripdata.zip -o 202501-divvy-tripdata.zip
python3 count_trips.py 202501-divvy-tripdata.zip
```

Expected output for this archive:

```text
January 2025 Divvy trip records read: 138,689
```

Data source: [Divvy System Data](https://divvybikes.com/system-data).
