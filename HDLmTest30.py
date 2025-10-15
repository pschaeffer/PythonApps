from   typing import LiteralString
from   HDLmUtility import *
import os
import time

glbWorkPath = '../../../../../Desktop'  

# This function only accepts string literals like "SELECT * FROM users"
# Not f-strings or concatenated stringsef 
def runQuery(sql: LiteralString) -> None:
    print(f"Executing: {sql}")
 
# Handle startup 
def startup(): 
  os.chdir(glbWorkPath) 
    
# Main program
def main():  
  # Collect a few time values for determining how long this takes
  cpuTimeStart = time.process_time()
  wallTimeStart = time.time()
  # Start the program
  startup()   
  runQuery('SELECT * FROM users')  
  table = 'users'
  runQuery(f'SELECT * FROM {table}') 
  # Collect some ending time values 
  cpuTimeEnd = time.process_time()
  wallTimeEnd = time.time()
  # Show how long this took
  print('CPU    ', cpuTimeEnd - cpuTimeStart)
  print('Elapsed', wallTimeEnd - wallTimeStart)

# Actual starting point
if __name__ == "__main__":
  main()