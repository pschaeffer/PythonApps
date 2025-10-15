# This file was created to update the info column by adding "testResults"
# to the rows that have a scriptId but don't have "testResults".

from   HDLmAssert  import *
from   HDLmEmpty   import *
from   HDLmTree    import *
from   HDLmUtility import *
from   http        import HTTPStatus 
import json
import os
import time

glbDebug = False
glbWorkPath = '../../../../../Desktop'  

# Get some rows from the database
def getRows():
  # Set the system character to a standard value 
  systemCharacter = 'a'
  HDLmStateInfo.setEntriesSystemValue(systemCharacter)
  HDLmGlobals.activeEditorType = HDLmEditorTypes.passEnum
   # Get the rows from the database
  [responseBytes, responseCode] = HDLmTree.buildModificationTree()
  if responseCode != HTTPStatus.OK:
    errorText = f'Invalid response code ({responseCode}) received' 
    HDLmAssert(False, errorText)
  # Get the rows in JSON format
  # print(responseBytes[446000:447000])
  # for i in range(445760, 445770):
  #   print(i, responseBytes[i])
  responseJsonStr = responseBytes.decode('UTF-8')
  # Get an object from the JSON string
  responseDict = json.loads(responseJsonStr)
  # Get the actual rows
  rows = responseDict['data']
  return rows

# Process a single row
def processRow(row):
  # Get a few constant values that we will need later
  hdlmReportsStr = HDLmDefines.getString('HDLMREPORTSNODENAME')
  hdlmReportStr = HDLmDefines.getString('HDLMREPORTNAMEPREFIX')
  # Get the content of the row info column  
  rowInfoStr = row['info']
  rowInfoDict = json.loads(rowInfoStr)
  # Get the row ID from the row     
  rowIdStr = row['id']
  rowIdInt = json.loads(rowIdStr) 
  # Get the details (an HDLmMod) from the row     
  rowDetailsDict = rowInfoDict['details']
  # Get the node path from the row info dictionary
  rowNodePath = rowInfoDict['nodePath']
  rowNodePathLen = len(rowNodePath)
  # Check if this is a node we care about
  if ('scriptId' in rowDetailsDict):
    if ('testResults' not in rowDetailsDict):
      rowDetailsDict['testResults' ] = '*'
      rowDetailsStr = json.dumps(rowDetailsDict); 
      # rowDetailsStr = rowDetailsStr
      rowInfoStr = json.dumps(rowInfoDict)
      # rowDetailsStr = rowDetailsStr
      HDLmTree.passUpdateRowExtended(str(rowIdInt), 'info', '-17') 
  return

# Process each row
def processRows(rows):
  index = 0
  for row in rows:
    index += 1
    if glbDebug:
      print(f'Processing row {index} of {len(rows)}')
    # if index == 180:
    #   index = index
    # Process each row
    processRow(row)
  return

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
  # Get the rows from the database
  rows = getRows()
  # Process the rows
  processRows(rows)
  # Collect some ending time values 
  cpuTimeEnd = time.process_time()
  wallTimeEnd = time.time()
  # Show how long this took
  print('CPU    ', cpuTimeEnd - cpuTimeStart)
  print('Elapsed', wallTimeEnd - wallTimeStart)

# Actual starting point
if __name__ == "__main__":
  main()