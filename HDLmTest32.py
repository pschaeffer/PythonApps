# This file was created to set the report column in the database, as need be

from   HDLmAssert  import *
from   HDLmTree    import *
from   HDLmUtility import *
from   http        import HTTPStatus 
import json
import os
import time

glbDebug = True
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
  # print(responseBytes[445000:446000])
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
  rowInfoObj = json.loads(rowInfoStr)
  # Get the row ID from the row     
  rowIdStr = row['id']
  rowIdObj = json.loads(rowIdStr)
  # Get the node path from the row info object
  rowNodePath = rowInfoObj['nodePath']
  rowNodePathLen = len(rowNodePath)
  reportName = ''
  # This code check for a report that is part of a company
  # The dummy loop below is used to allow break to work 
  while True:
    # check if the node path is too short to contain a report
    if rowNodePathLen < 5:
      break
    # Check if the 'Reports' node is in the node path
    nodeName = rowNodePath[3]
    if nodeName != hdlmReportsStr:
      break 
    # Check if we are handling a report node
    nodeName = rowNodePath[4] 
    if nodeName.startswith(hdlmReportStr) == True:
      reportName = nodeName
    break
  # This code check for a report that is not part of a company
  # The dummy loop below is used to allow break to work 
  while True:
    # check if the node path is too short to contain a report
    if rowNodePathLen < 3:
      break
    # Check if the 'Reports' node is in the node path
    nodeName = rowNodePath[1]
    if nodeName != hdlmReportsStr:
      break 
    # Check if we are handling a report node
    nodeName = rowNodePath[2]
    if nodeName.startswith(hdlmReportStr) == True:
      reportName = nodeName
    break
  # Do something with the report name, if we have one
  if reportName != '':
    HDLmTree.passUpdateRowExtended(str(rowIdObj), 'report', reportName) 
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