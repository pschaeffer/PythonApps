# This program compares two sets of HTML. They are 
# the raw HTML and the optimized HTML.     

from   bs4          import BeautifulSoup
from   deepdiff     import DeepDiff
from   HDLmAssert   import *  
from   HDLmUtility  import *
import html_to_json
import os
from   pprint       import pprint
from   print_schema import print_schema
import time

glbDebug = True
glbInput1 = '../Documents/Headlamp Software/Revenue Improver/v1.html' 
glbInput2 = '../Documents/Headlamp Software/Revenue Improver/optimized1.html' 
glbOutput1 = '../Documents/Headlamp Software/Revenue Improver/soup1.soup' 
glbOutput2 = '../Documents/Headlamp Software/Revenue Improver/soup2.soup' 
glbWorkPath = '../../../../../HeadlampJetty' 

# Compare two Beautiful Soup objects and return the differences
# This routine does not appear to be in use as of 2026-05-20. 
def compareSoups(soup1, soup2):
  diff = DeepDiff(soup1, soup2)
  print(diff)
  # Convert the soups to dictionaries for comparison
  dict1 = soup1.__dict__
  dict2 = soup2.__dict__
  # Use DeepDiff to find differences between the two dictionaries
  diff = DeepDiff(dict1, dict2, ignore_order = True)
  print(diff)
  return diff

# Get some Beautiful Soup from some HTML  
def getSoup(html):
  soup = BeautifulSoup(html, 'html.parser')
  return soup

# Read a file and return a list of lines
def readFile(fileName):
  rv = []
  count = 0
  try:
    with open(fileName, encoding="UTF-8") as file:
      for line in file:
        count += 1
        line = line.rstrip()
        rv.append(line)
  except IOError as e:
    errorText = 'File did not open - ' + fileName + '\n  ' + str(e)
    HDLmAssert(False, errorText)
  return rv

# Read a file and return it as a single string 
def readFileAsString(fileName):
  # Read the file as a list of lines  
  lines = readFile(fileName)
  # Join the lines together with newlines 
  rv = '\n'.join(lines)
  return rv

# Handle startup 
def startup(): 
  os.chdir(glbWorkPath)   

# Write a file from an object which is converted to a string 
def writeFileFromObject(obj, fileName):
  # Convert the object to a string
  objStr = str(obj)
  # Write the string to the file
  try:
    with open(fileName, 'w', encoding="UTF-8") as file:
      file.write(objStr)
  except IOError as e:
    errorText = 'File did not open - ' + fileName + '\n  ' + str(e)
    HDLmAssert(False, errorText)
    
# Main program
def main():  
  # Collect a few time values for determining how long this takes
  cpuTimeStart = time.process_time()
  wallTimeStart = time.time()
  # Start this program 
  startup()
  # Read the input files as strings
  input1Str = readFileAsString(glbInput1)
  input2Str = readFileAsString(glbInput2)  
  # Convert the HTML strings to JSON dictionaries
  # output1_dict = html_to_json.convert(input1Str)
  # output2_dict = html_to_json.convert(input2Str)
  # Show the JSON dictionaries
  # HDLmUtility.showValue(output1_dict)
  # HDLmUtility.showValue(output2_dict)
  # Get some Beautiful Soup objects from the HTML strings
  soup1 = getSoup(input1Str) 
  soup2 = getSoup(input2Str) 
  # Pretty print the soups to see what they look like. This is just for debugging.
  # pprint(soup1, indent=2)
  # pprint(soup2, indent=2)
  # print_schema(soup1)
  # HDLmUtility.showValue(soup2, ignore_order = True)  
  # Note, that the 'ignore_order' parameter is not used.
  # It is provided for future use.
  # diffList = HDLmUtility.compareValues(soup1, soup2, ignore_order = True)  
  # print ('After compare')
  # Collect some ending time values 
  # HDLmUtility.writeOutputFile(str(soup1), glbOutput1)
  # HDLmUtility.writeOutputFile(str(soup2), glbOutput2)
  writeFileFromObject(soup1, glbOutput1)
  writeFileFromObject(soup2, glbOutput2)
  cpuTimeEnd = time.process_time()
  wallTimeEnd = time.time()
  # Show how long this took
  print('CPU    ', cpuTimeEnd - cpuTimeStart)
  print('Elapsed', wallTimeEnd - wallTimeStart)
# Actual starting point
if __name__ == "__main__":
  main()