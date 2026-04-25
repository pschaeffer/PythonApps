# This program compares two sets of HTML. They are 
# the raw HTML and the optimized HTML. 

from   bs4          import BeautifulSoup
from   deepdiff     import DeepDiff
from   HDLmAssert   import *  
from   HDLmUtility  import *
import os
import time

glbDebug = True
glbInput1= '../desktop/v1.html' 
glbInput2= '../desktop/optimized1.html' 
glbWorkPath = '../../../../../HeadlampJetty' 

# Compare two Beautiful Soup objects and return the differences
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
    
# Main program
def main():  
  # Collect a few time values for determining how long this takes
  cpuTimeStart = time.process_time()
  wallTimeStart = time.time()
  # Start this program 
  startup()
  input1Str = readFileAsString(glbInput1)
  input2Str = readFileAsString(glbInput2) 
  # Get some Beautiful Soup objects from the HTML strings
  soup1 = getSoup(input1Str) 
  soup2 = getSoup(input2Str) 
  diffList = HDLmUtility.compareValues(soup1, soup2, ignore_order = True)  
  # Collect some ending time values 
  cpuTimeEnd = time.process_time()
  wallTimeEnd = time.time()
  # Show how long this took
  print('CPU    ', cpuTimeEnd - cpuTimeStart)
  print('Elapsed', wallTimeEnd - wallTimeStart)
# Actual starting point
if __name__ == "__main__":
  main()