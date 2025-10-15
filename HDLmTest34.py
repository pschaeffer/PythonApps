# This program fixes a set of Java files. The Java files are 
# actually standard text files. This program adds final as  
# needed to procedure declarations. The program reads in all
# of the files, modifies them as needed, and then writes
# the modified files back to disk.

from   HDLmEnums    import *
from   HDLmUtility  import *
import os
import time

glbDebug = True
glbWorkPath = '../../../../../HeadlampJetty/workspace-4.33.0/ProxyServerA/src/com/headlamp' 

# This routine find the first token (if any) after a left parenthesis.
# The returned index points to the first token after the left parenthesis.
# A boolean value is also returned to indicate if the left parenthesis was
# found.
def findFirstTokenAfterLeftParen(inStrVec, tokIndex):
  # Get the length of the token vector
  inStrVecLen = len(inStrVec)
  # Show that we have not found the left parenthesis, so far
  leftParenFound = False
  # While we have any tokens left, check if the current
  # token is a left parenthesis. If it is, then we are 
  # mostly done.
  while tokIndex < inStrVecLen:
    # Get the current token
    token = inStrVec[tokIndex]
    if token.tokType == HDLmTokenTypes.operator and token.value == '(':
      leftParenFound = True
      # Skip the left parenthesis token
      tokIndex += 1
      break
    tokIndex += 1
  return [leftParenFound, tokIndex] 

# Fix one file
def fixFile(fileEntry):
  # Get all of the lines in the input file
  lines = fileEntry.getLines()
  inLinesLen = len(lines)
  # Set up a few values for use below
  outLines = []
  scanOutErrors = 0
  scanBraceCount = 0
  inLineCount = 0
  # Check each line in the input file. No actual changes are 
  # made until the end of the file is reached and no errors
  # were detected and the brace count is zero.
  for line in lines:
    inLineCount += 1
    # Convert the current line to a vector of tokens. Note that
    # no quote characters are passed to the tokenizer. This is 
    # because we don't want any unmatched quotes errors.
    inStrVec = getTokensFromString(line, '')
    # Check if the vector of tokens is None, which indicates
    # that an error was detected while trying to get the tokens.
    if inStrVec is None:
      print('Error - Unable to get tokens from string') 
      print(fileEntry.getFileName(), inLineCount, line)
      scanOutErrors += 1
      continue
    # Reset the brace counter, as need bed
    scanBraceCount = resetBraceCount(inStrVec, scanBraceCount)
  # Reprocess all of the lines in the input file
  braceCount = 0
  inLineCount = 0
  # Set a few value for the loop below
  inProcedureFirstLine = False
  inProcedureStart = False
  # Build some tokens for use later
  finalToken = HDLmToken(HDLmTokenTypes.identifier, 1, 'final')
  blankToken = HDLmToken(HDLmTokenTypes.space, 2, ' ')
  # Report that a file could not be fixed   
  if scanBraceCount != 0 or scanOutErrors != 0:
    print('Error - Unable to fix file', fileEntry.getFileName(), 'Brace count:', scanBraceCount, 'Errors:', scanOutErrors)
  # Process all of the lines in the input file
  for line in lines:
    inLineCount += 1
    insertTokensArray = []
    # Check if the current line can't be used
    # print('Fsxing', fileEntry.getFileName())
    if scanBraceCount != 0:
      break
    if scanOutErrors != 0:
      break
    # print(braceCount, line)
    # Save the brace count at the start of processing the 
    # current line
    entryBraceCount = braceCount
    # print('Fz3ing', fileEntry.getFileName(), line)
    # Convert the current line to a vector of tokens. Note that
    # no quote characters are passed to the tokenizer. This is 
    # because we don't want any unmatched quotes errors.
    inStrVec = getTokensFromString(line, '')
    # Reset the brace counter, as need bed
    braceCount = resetBraceCount(inStrVec, braceCount)
    # Check if a procedure declaration might be present
    while True:
      if entryBraceCount != 1:
        break
      # Check for the start of a procedure declaration
      # The first stop is to skip a leading blank token
      tokIndex = skipBlankTokens(inStrVec, 0)
      firstToken = inStrVec[tokIndex] 
      firstValue = firstToken.value
      # Check if the first token is 'public', 'private', or 'protected'
      if firstValue != 'private' and \
         firstValue != 'public' and  \
         firstValue != 'protected':
        break
      # Skip past the access type token 
      tokIndex += 1
      # Skip past all of the tokens until we find the 
      # opening parenthesis 
      [leftParenFound, tokIndex] = findFirstTokenAfterLeftParen(inStrVec, tokIndex)
      # Check if we found a left parenthesis. If not, then the
      # current line can't be a procedure declaration.
      # print('Fs1ing', fileEntry.getFileName())
      if leftParenFound == False:
        break    
      # print('Fs2ing', fileEntry.getFileName())
      # Some lines should just be skipped
      if 'LoggerFactory' in line:
        leftParenFound = False
      if ' = ' in line:
        leftParenFound = False
      # Display the current line if the left parenthesis was 
      # 'found'
      # print('Fxxing', fileEntry.getFileName())
      if not leftParenFound:      
        break
      # At this point, we have found the start of a procedure
      # declaration
      inProcedureStart = True      
      inProcedureFirstLine = True
      # print('Fz2ing', fileEntry.getFileName(), line)
      break
    # We might be in a procedure declaration or we might not
    # be. If we are, then we need to process the parameters
    # of the procedure declaration.
    # print('Fz4ing', fileEntry.getFileName(), line)
    if inProcedureStart == False:
      outLines.append(line)
      continue
    # print('Fz5ing', fileEntry.getFileName(), line)  
    tokIndex = 0
    # print('Fszing', fileEntry.getFileName())
    # This might be the first line of a procedure declaration or
    # it might not be. If it is, then we need to skip past several
    # tokens. 
    if inProcedureFirstLine:
      inProcedureFirstLine = False
      # Skip past all of the tokens until we find the 
      # opening parenthesis 
      [leftParenFound, tokIndex] = findFirstTokenAfterLeftParen(inStrVec, tokIndex)
    # Get all of the parameters on the current line
    # in a loop
    while True:
      # Set a few values for the loop below
      skipCurrentParm = False
      # print('Fyxing', fileEntry.getFileName())
      tokIndex = skipBlankTokens(inStrVec, tokIndex)
      saveTokIndex = tokIndex
      # print('Fz13ing', fileEntry.getFileName(), tokIndex)
      [outParmVec, tokIndex, noMoreParms, commaFound, rightParenFound] = getNextParm(inStrVec, tokIndex)
      # print('Fz14ing', fileEntry.getFileName(), tokIndex)
      # Check if we found a right parenthesis. If so, then we
      # are done processing the parameters
      if rightParenFound:
        # print('Fz10ing', fileEntry.getFileName(), line)
        inProcedureStart = False
      # Some parameter may already be 'final'. If so, then
      # just skip them.
      if len(outParmVec) > 0 and outParmVec[0].value == 'final':
        skipCurrentParm = True
      # print('Fz1ing', fileEntry.getFileName(), line)
      parmStr = HDLmString.convertTokens(outParmVec)
      # Skip some parameters
      if parmStr == '' or parmStr == ' ':
        skipCurrentParm = True
      if skipCurrentParm == False:
       insertTokensArray.append(saveTokIndex)
      if skipCurrentParm == False:
        print(parmStr, inLineCount, fileEntry.getFileName())
      if noMoreParms:
        # print('Fz12ing', fileEntry.getFileName(), line)
        break
    # Terminate processing of the current line
    if len(insertTokensArray) > 0:
      for index in reversed(insertTokensArray):
        inStrVec.insert(index, blankToken)
        inStrVec.insert(index, finalToken)
    # Rebuild the current line with (possibly) some changes 
    # and copy the current line to the output lines list
    newLine = HDLmString.convertTokens(inStrVec)
    outLines.append(newLine)
    continue    
  # Get the number of output lines
  outLinesLen = len(outLines)  
  # Check if any errors were detected
  if scanOutErrors == 0 and scanBraceCount == 0:
    # Make sure that the number of output lines is the same
    # as the number of input lines. If not, then report an error.
    if inLinesLen != outLinesLen:
      print('Input lines:', inLinesLen)
      print('Output lines:', outLinesLen)
    else:
      fileEntry.replaceLines(outLines)
  else: 
    pass
    # print(fileEntry.getFileName(),       \
    #       'Errors - ', scanOutErrors,    \
    #       'Input lines:', inLinesLen,    \
    #       'Output lines:', outLinesLen,  \
    #       'Brace count:', scanBraceCount) 

# Fix all of the files in the list passed by the caller.
def fixFiles(fileList):
  # Handle each output file
  for fileEntry in fileList:
    # fixFile(fileEntry)
    if fileEntry.getFileName().startswith('HDLm'):
      fixFile(fileEntry)
  return

# Get the next parameter from the vector of tokens
def getNextParm(inStrVec, tokIndex):
  commaFound = False
  noMoreParms = False
  rightParenFound = False
  angleBracketCount = 0
  # Get the length of the token vector
  outParmVec = []
  inStrVecLen = len(inStrVec)
  parenCount = 1
  while tokIndex < inStrVecLen:
    token = inStrVec[tokIndex]
    tokIndex += 1
    # Check if the current token is an operator
    if token.tokType == HDLmTokenTypes.operator:
      if token.value == ',': 
        # Check if the comma is inside angle brackets. If
        # it is, then it is part of a template parameter
        # list and not a parameter separator.
        if angleBracketCount == 0:
          commaFound = True
          break
      elif token.value == ')': 
        noMoreParms = True
        rightParenFound = True
        break
      elif token.value == '<':
        angleBracketCount += 1
      elif token.value == '>':
        angleBracketCount -= 1
    # Check for the sentinel token
    if token.tokType == HDLmTokenTypes.end:
      noMoreParms = True
      break
    # Add the current token to the output parameter vector  
    outParmVec.append(token)
  return [outParmVec, tokIndex, noMoreParms, commaFound, rightParenFound]

# This routine gets a set of tokens from a string. The caller 
# provides the string and the quote character (more than one
# quote character can be passed). A vector is returned to the
# caller unless an exception is detected. If an exception is 
# detected, then None is return to the caller.
def getTokensFromString(inStr, quoteChar):
  errorDetected = False 
  try:
    inStrVec = HDLmString.getTokens(inStr, quoteChars = quoteChar)
  except Exception as e:
    errorDetected = True
  if errorDetected:
    return None
  return inStrVec

# This routine reset the brace counter as need be 
def resetBraceCount(inStrVec, braceCount):
  # Process all of the tokens
  for token in inStrVec:
    if token.tokType != HDLmTokenTypes.operator:
      continue
    # Get the value of the current token
    tokenValue = token.value
    if tokenValue == '{':
      braceCount += 1
    elif tokenValue == '}':
      braceCount -= 1   
  return braceCount

# This routine skips zero or more blank tokens. The returned
# index points to the first non-blank token or to the end of
# the vector of tokens  (which is, of course, also a non-blank
# token).
def skipBlankTokens(inStrVec, tokIndex):
  # Get the length of the token vector
  inStrVecLen = len(inStrVec)
  # While we have any tokens left, check if the current
  # token is a blank. If it is, then skip it.
  while tokIndex < inStrVecLen:
    # Get the current token
    token = inStrVec[tokIndex]
    # Check if the current token is a blank
    if token.tokType != HDLmTokenTypes.space:
      break
    # Skip the current (blank) token
    tokIndex += 1
  return tokIndex

# Handle startup 
def startup(): 
  os.chdir(glbWorkPath)   
    
# Main program
def main():  
  # Collect a few time values for determining how long this takes
  cpuTimeStart = time.process_time()
  wallTimeStart = time.time()
  # Start merging files 
  startup() 
  # Build the new CA Certs file
  fileNameList = HDLmUtility.getFileList('.')
  fileNameListLen = len(fileNameList)
  fileNamelist = sorted(fileNameList, key=lambda s: s.casefold())
  # Read all of the files
  fileList = HDLmUtility.readFiles(fileNameList)
  # Fix all of the files
  fixFiles(fileList)
  # Write out all of the files
  # HDLmUtility.writeOutputFiles(fileList)
  # Collect some ending time values 
  cpuTimeEnd = time.process_time()
  wallTimeEnd = time.time()
  # Show how long this took
  print('CPU    ', cpuTimeEnd - cpuTimeStart)
  print('Elapsed', wallTimeEnd - wallTimeStart)

# Actual starting point
if __name__ == "__main__":
  main()