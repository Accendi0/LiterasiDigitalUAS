from getpass import getpass
import mysql.connector

username = input("Username MySQL [root]: ").strip() or "root"
password = getpass("Password MySQL: ")

with mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user=username,
    password=password,
    database="agrisense_ai",
) as koneksi:
    with koneksi.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM sensor_readings")
        jumlah = cursor.fetchone()[0]
        print(f"Berhasil terhubung. Jumlah data sensor: {jumlah}")