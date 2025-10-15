from   HDLmUtility import *
import os
import time

glbBlocks = []
glbDebug = True
glbInJsFile = 'HDLmBuildRulesOld.js' 
glbOutJsFile = 'HDLmBuildRulesNew.js' 
glbInVariantFile = 'variantin.txt' 
glbOutVariantFile = 'variantout.txt' 
glbWorkPath = '../../../../../Desktop'  

# Add blocks to the JavaScript lines
def addBlocks(inLines, blocks):
  addBlock = False
  letAddTreeNodeString1Found = False
  returnAddTreeNodeString = False
  blockIndex = -1
  # Create the list of output lines
  outLines = []
  for line in inLines:
    # Look for a special line that starts the section 
    # that should be modified
    if 'let addTreeNodeString1' in line:
      letAddTreeNodeString1Found = True
    # Look for a special line that ends the section 
    # that should be modified
    if 'return addTreeNodeString' in line:
      returnAddTreeNodeString = True
    # Check for a line that must be fixed
    if "'    [' +" in line and \
       letAddTreeNodeString1Found and \
       not returnAddTreeNodeString:
      line = line.replace("'    [' +", "'    [\"' +")
      blockIndex += 1
      currentBlock = blocks[blockIndex]      
      addBlock = True
    if "'    ],' +" in line and \
       letAddTreeNodeString1Found and \
       not returnAddTreeNodeString:
      line = line.replace("'    ],' +", "'    \"],' +")  
    outLines.append(line)
    # Add a block of lines if requested
    if addBlock:
      outLines.extend(currentBlock)
      addBlock = False      
  return outLines  

# Process a line and generate an output line 
def processLine(inLine, addABlank = False):
  # Define a prefix for each output line
  prefixTxt = "                         '"
  # Make the prefix string one blank longer if requested
  if addABlank:
    prefixTxt = ' ' + prefixTxt
  # Define a suffix for the output line
  suffixTxt = "' +"
  # Fix a bug in the input line
  if 'windowself'   in inLine or \
     'windowtop'    in inLine or \
     'documentbody' in inLine:
    # This is a fix for a bug where 'windowself' was used instead of 'window.self'
    inLine = inLine.replace("windowself", "window.self")
    # This is a fix for a bug where 'windowtop' was used instead of 'window.top'  
    inLine = inLine.replace("windowtop", "window.top")
    # This is a fix for a bug where 'documentbody' was used instead of 'document.body'  
    inLine = inLine.replace("documentbody", "document.body")
  # Turn all alerts into comments
  if 'alert(' in inLine:
    # Replace 'alert(' with '/* alert('
    inLine = inLine.replace("alert(", "/* alert(")
    inLine = inLine.replace(");", "); */")
  # Make some changes to some comment lines. These changes terminate
  # the current comment.
  if '//' in inLine:  
    inLine = inLine + ' \\\\' + 'n'
  # Make the current function, self-executing
  inLine = inLine.replace('document.addEventListener("DOMContentLoaded",', '(')
  # Only make the current function self-executing if it is
  # the last function in a script. We do not want to make
  # 'forEach' and 'addEventListener' self-executing. Only
  # the function that contains the script code should be
  # made self-executing. 
  searchForText = '})'
  searchForTextFind = inLine.find(searchForText)
  if searchForText in inLine and \
     searchForTextFind == 0:
    inLine = inLine.replace('});', '})();')
  # Make some changes so that percent signs can be sent to 
  # the host. Note that URL decoding is used on the host 
  # side so that a percent sign must be send as '%25'.
  inLine = inLine.replace('%', '%25')
  # Escape single quotes in the input line
  inLine = inLine.replace("'", "\\'")
  # Escape double quotes in the input line
  inLine = inLine.replace('"', '\\\\"')
  # Add the prefix and suffix to the input line
  outLine = prefixTxt + inLine + suffixTxt
  return outLine

# Process the input lines and return the output lines
def processLines(inLines):
  global glbBlocks
  addABlank = False
  beforeDocumentLine = True
  currentDocumentLine = False
  endLine = False
  currentBlock = []
  listOfBlocks = []
  outLines = []
  for line in inLines:
    # Remove leading and trailing whitespace
    tempLine = line.strip()
    # Skip empty lines
    if not tempLine:
      continue
    # Process the current line
    if 'variant 10' in line:
      addABlank = True
    outLine = processLine(line, addABlank)
    # Process the line 
    outLines.append(outLine)
    # Add the current line to the current block
    currentDocumentLine = False
    if '( function()' in outLine:
      beforeDocumentLine = False
      currentDocumentLine = True
    # Check if we have reached the end of a block    
    endLine = False
    if "'})();' +" in outLine:
      endLine = True
      beforeDocumentLine = True
    # Check if the current line should be skipped
    if beforeDocumentLine == False or \
       currentDocumentLine == True or \
       endLine == True:
      currentBlock.append(outLine)
    # Check if we have reached the end of a block    
    if endLine:
      listOfBlocks.append(currentBlock)
      currentBlock = []
  # Save the list of blocks
  glbBlocks = listOfBlocks    
  return outLines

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
  # Read the input file as a list of lines
  inVariantLines = HDLmUtility.readInputFile(glbInVariantFile)
  # Process each line
  outVariantLines = processLines(inVariantLines)
  # Write the output lines to a file
  HDLmUtility.writeOutputFile(outVariantLines, glbOutVariantFile)
  # Read the JavaScript file and process it
  inJsLines = HDLmUtility.readInputFile(glbInJsFile)
  # Process each JavaScript line
  outJsLines = addBlocks(inJsLines, glbBlocks)
  # Write the output JavaScript lines to a file
  HDLmUtility.writeOutputFile(outJsLines, glbOutJsFile)
  # Collect some ending time values 
  cpuTimeEnd = time.process_time()
  wallTimeEnd = time.time()
  # Show how long this took
  print('CPU    ', cpuTimeEnd - cpuTimeStart)
  print('Elapsed', wallTimeEnd - wallTimeStart)

# Actual starting point
if __name__ == "__main__":
  main()