import mysql.connector

def dbconn_dev_iot():
    try:
        conn = mysql.connector.connect(
            host= "localhost",
            user= "root",
            password= "root",
            database= "iot_server"
                )
        return conn
    except mysql.connector.Error as err:
        output = {"status": "Failed", "statusCode": 501,"message": f"Error while connecting database: {str(err)}"}
        return output