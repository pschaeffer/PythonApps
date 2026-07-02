# Class for providing utility functions. This is considered to be a low-level
# routine that can not import any higher-level routines. The ban on imports is
# required to avoid Python circular import errors.  This code uses PycURL for 
# the actual network I/O.
   
from   HDLmConfigInfo import *
from   HDLmDefines    import *
from   HDLmDifference import *
from   HDLmError      import *
from   HDLmFileObj    import *
from   HDLmGlobals    import *
from   HDLmStateInfo  import *
from   HDLmString     import *
from   ctypes         import c_int16, c_int32
from   io             import BytesIO
import json
import os
import pycurl
import subprocess
import sys
import urllib.parse

glbCertifi = 'C:\\Python313\\Lib\\site-packages\\certifi\\cacert.pem'
  
class HDLmUtility(object):
  # Build a bridge rest API query from values passed by
  # the caller. The returned value is the query string.
  @staticmethod
  def buildBridgeRestQuery(colName):
    # Make sure the first argument passed by the caller is a string
    if type(colName) is not str:
      errorText = f'Column name value ({colName}) passed to buildBridgeRestQuery is not a string'
      HDLmAssert(False, errorText) 
    queryStr = ''
    # Build the content string for use below. 
    valueModified = HDLmUtility.getContentString()
    # Actually build the suffix string 
    queryStr += 'q=[[['
    queryStr += "'"
    queryStr += colName
    queryStr += "'"
    queryStr += ",'eq',"
    queryStr += "'"
    queryStr += valueModified
    queryStr += "'"
    queryStr += ','
    queryStr += "'"
    queryStr += valueModified
    queryStr += "'"
    queryStr += ']]]'
    return queryStr 
  # Change the current working directory to the value passed by the caller
  @staticmethod
  def changeDirectory(directoryValue):
    os.chdir(directoryValue)
    return
  # This method compares two values for equality. The values 
  # can be of any type, including lists, dicts, sets, and objects. 
  # Of course, values can be nested to any level, as well. 
  # The method returns a list of differences to the caller.
  #
  # Each difference is represented as a object of type HDLmDifference. 
  # The list of differences is empty if the two values are the same.
  # The caller can use the list of differences to determine if the 
  # two values are the same or not. 
  #
  # This is the high-level routine. The low-level routine is responsible 
  # for the actual comparison. In some cases (many) the process is recursive. 
  # The level and path values are used to keep track of the current level of
  # recursion and the current path in the object. The list of differences is 
  # returned to the caller. The list of differences is empty if the two values
  # are the same. The list of differences has one or more entries if the two 
  # values are different.
  @staticmethod
  def compareValues(value1, value2, **kwargs):
    # Set the initial value for return value from the 
    # low-level routine
    rv = True
    # Intialize values for the level and path and the comparison counter and the ID dictionary. 
    # The level and path are used to keep track of the current level of recursion and the 
    # current path into the object. The comparison counter is used to keep track 
    # of the number of comparisons made. The comparison counter is actually a 
    # mutable value that is passed to the low-level routine. The low-level routine
    # updates the comparison counter as it makes comparisons. The caller can use
    # the comparison counter to get an idea of how much work was done by the 
    # comparison routine. The ID dictionary is used to keep track of what objects
    # have already been processed.
    curLevel = 0
    curPath = ''
    compCount = c_int32(0)
    idDict = {}
    # This is the list of differences that will be returned to the caller. Each
    # entry in the list is an object of type HDLmDifference. The list will be
    # empty if the two values are the same. The list will have one or more
    # entries if the two values are different.
    diffList = []
    # Convert the keyword arguments passed by the caller to a object
    # that can be passed to the low-level routine. 
    kwargsObj = {}      
    for key, value in kwargs.items():
      kwargsObj[key] = value
    # Call the low-level routine to get the list of differences
    rv = HDLmUtility.compareValuesLow(value1, value2, curLevel, curPath, compCount, idDict, diffList, kwargsObj)    
    return diffList
  # This routine gets a dictionary and a set from a list of values. The dictionary is used to get
  # the index for a value in the list. The set is used to get the unique values in the list.
  @staticmethod
  def compareValuesGetDictAndSet(value):
    # Create an empty dictionary and an empty set. We will fill these in below. 
    # The dictionary is used to get the index for a value in the list. The set 
    # is used to get the unique values in the list.
    valueDict = {}
    valueSet = set()
    # Process each value in the list. Add the value to the set of unique values.
    # Add the value and its index to the dictionary.
    for index, valueEntry in enumerate(value):
      # In all cases, get a string value for the entry in the list. 
      # The string value is used as the key in the dictionary and the 
      # add to the set. We use a string value because some of the values 
      # in the list may be unhashable (like dicts and lists). The string 
      # value is also used to limit the size of the key in the dictionary 
      # and set. We limit the size of the key to 40 characters. This is 
      # done to avoid memory issues with very large keys.
      valueEntryStr = str(valueEntry)
      if len(valueEntryStr) > 40:
        valueEntryStr = valueEntryStr[:40] 
      # Update the dictionary and the set the string value of the list entry. 
      # The dictionary is used to get the index for a value in the list. The 
      # set is used to get the unique values in the list.
      valueDict[valueEntryStr] = index
      valueSet.add(valueEntryStr)
    # Return the finished dictionary and set to the caller. The dictionary is 
    # used to get the index for a value in the list. The set is used to get 
    # the unique values in the list.  
    return [valueDict, valueSet]
  # This routine gets a list of index values from a set of unique values. The 
  # dictionary is used to get the index for a value in the set.
  @staticmethod
  def compareValuesGetIndexList(valueDict, valuesUnique):
    # Create an empty list to hold the index values. We will fill in this list 
    # below. The dictionary is used to get the index for a value in the set of 
    # unique values.
    indexList = []
    # Process each unique value in the set. Get the index for the unique value
    # from the dictionary and add it to the list of index values.
    for value in valuesUnique:
      indexList.append(valueDict[value])
    # Return the finished index list to the caller. The index list is used 
    # to get the index for a value that should be compared. 
    return indexList
  # This routine compare two lists for equality. The routine is called by 
  # the low-level routine. This routine returns a boolean value to the caller. 
  # The boolean value is True if the two lists are the same and False if the
  # two lists are different. Differences in length and order are ignored by this
  # routine. The level and path values are used to keep track of the current level 
  # of recursion and the current path in the object. This routine may update the  
  # list of differences. 
  # 
  # The lists may be of unequal length. The lists may be in differnet
  # orders. This routine can handle those cases. The kwargsObj value 
  # is used to pass any keyword arguments from the high-level routine
  # to this routine and on down to any lower-level routines.
  @staticmethod
  def compareValuesLists(value1, value2, curLevel, curPath, compCount, idDict, diffList, kwargsObj):
    # We assume that the values are the same until we find a difference. 
    # If we find a difference, then we will add a difference object to 
    # the list of differences. The difference object will have the current 
    # level, the current path, and a description of the difference. The 
    # level and path are used to help the caller understand where the
    # difference is in the object. The description is used to help the 
    # caller understand what the difference is.
    rv = True
    # Save the current path value. We will need it below to build the 
    # path value 
    curPathBase = curPath
    # Set a few initial values for the lists of indexes for the two lists.
    # The lists of indexes are used to get the actual data values to be 
    # compared. 
    value1ListIndex = []
    value2ListIndex = []
    # Get a dictionary and a set for each list. The dictionary is used to get 
    # the index for a value in the list. The set is used to get the unique
    # values in the list.    
    [value1Dict, value1Set] = HDLmUtility.compareValuesGetDictAndSet(value1)
    [value2Dict, value2Set] = HDLmUtility.compareValuesGetDictAndSet(value2)
    # Get the unique values in the two sets 
    valuesUnique = value1Set.intersection(value2Set)
    # Get the index values for each of the unique values
    value1ListIndex = HDLmUtility.compareValuesGetIndexList(value1Dict, valuesUnique)
    value2ListIndex = HDLmUtility.compareValuesGetIndexList(value2Dict, valuesUnique)
    # Call the low-level comparison routine to compare the two values. The differences
    # are added to the list of differences.
    for index, value1ListEntry in enumerate(value1ListIndex):
      # Build the path value for this entry 
      curPath = curPathBase + '/index ' + str(index)
      value1Entry = value1[value1ListIndex[index]]
      value2Entry = value2[value2ListIndex[index]]
      rv = HDLmUtility.compareValuesLow(value1Entry, \
                                        value2Entry, \
                                        curLevel,    \
                                        curPath,     \
                                        compCount,   \
                                        idDict,      \
                                        diffList,    \
                                        kwargsObj)
      # Check if the values mismatch
      if rv == False:
        return rv
    return rv
  # This is the low-level routine that does the actual comparison. The 
  # caller should not call this routine directly. The caller should call 
  # the high-level routine instead. This routine returns a boolean value to 
  # the caller. The boolean value is True if the two values are the same
  # and False if the two values are different. This is a recursive routine that 
  # calls itself, as need be. The level and path values are used to keep track 
  # of the current level of recursion and the current path in the object.
  @staticmethod
  def compareValuesLow(value1, value2, curLevel, curPath, compCount, idDict, diffList, kwargsObj):
    # We assume that the values are the same until we find a difference. 
    # If we find a difference, then we will add a difference object to 
    # the list of differences. The difference object will have the current 
    # level, the current path, and a description of the difference. The 
    # level and path are used to help the caller understand where the
    # difference is in the object. The description is used to help the 
    # caller understand what the difference is.
    rv = True
    # The level is always incremented at the beginning of this routine. 
    # The level is used to determine the level of recursion.
    curLevel += 1
    if curLevel == 4:
      curLevel = curLevel
    # The number of comparisons is incremented at the beginning of this routine. 
    # The comparison counter is used to keep track of the number of comparisons made. 
    # The caller can use the comparison counter to get an idea of how much work was 
    # done by the comparison routine.
    compCount.value += 1
    # Show that type has not yet been updated
    type1Updated = False
    type2Updated = False
    # Get the type of each value passed by the caller. The type is used 
    # to determine how to compare the two values.
    type1Original = str(type(value1))
    type2Original = str(type(value2)) 
    type1Match = type1Original
    type2Match = type2Original
    # Fix a few values of type1Original and type2Original. For 
    # example, we want to treat all strings as strings, even 
    # if they are Beautiful Soup strings. 
    # if type1Original == "<class 'bs4.element.Doctype'>":
    #   type1Match = "<class 'str'>"
    #   type1Updated = True
    # if type2Original == "<class 'bs4.element.Doctype'>":
    #   type2Match = "<class 'str'>" 
    #   type2Updated = True
    # if type1Original == "<class 'bs4.element.NavigableString'>":
    #   type1Match = "<class 'str'>"
    #   type1Updated = True
    # if type2Original == "<class 'bs4.element.NavigableString'>":
    #   type2Match = "<class 'str'>"   
    #   type2Updated = True
    # Fix a few values of type1Original and type2Original. For example, we want to treat all 
    # soups (Beautiful Soup objects) as 'object's, even if they are different.
    callerType = 'Compare'
    type1Match, type1Updated = HDLmUtility.fixType(callerType, curLevel, type1Original, type1Match, type1Updated)
    type2Match, type2Updated = HDLmUtility.fixType(callerType, curLevel, type2Original, type2Match, type2Updated)
    # if '.' in type1Original and not type1Updated:
    #   type1Match = "<class 'object'>"
    #   type1Updated = True
    #  '.' in type2Original and not type2Updated:
    #   type2Match = "<class 'object'>" 
    #   type2Updated = True
    # print('type1Original 222: ', type1Original)
    # print('type2Original 223: ', type2Original)
    # print('compCount 258: ', compCount.value, type1Original, curPath)
    # Check if the types of the two values are different. If they are different, 
    # then build a difference object and return it to the caller.
    # if type1Original == "<class 'bs4.element.Comment'>":
    #   type1Original = type1Original
    # if type2Original == "<class 'bs4.element.Doctype'>":
    #   type2Original = type2Original  
    typesMismatch = False
    if type1Original != type2Original:         
      typesMismatch = True
      if type1Original == "<class 'bs4.element.Comment'>" and \
         type2Original == "<class 'bs4.element.Doctype'>":
        typesMismatch = False
    if typesMismatch:  
      diffObj = HDLmDifference(curLevel, curPath, compCount, 'Types mismatch')
      diffList.append(diffObj)
    # if type1Original != type2Original:  
    #   diffObj = HDLmDifference(curLevel, curPath, compCount, 'Types mismatch')
    #   diffList.append(diffObj)
      rv = False
      return rv
    # Check if we already processed an object. The current object is skipped if 
    # we already processed it. This is done to avoid infinite recursion. The ID
    # dictionary is used to keep track of what objects have already been processed.
    #
    # This code is different than the show code, because we only check objects here 
    # and not other types
    skipComparison = False
    if type1Match == "<class 'object'>":
      idValue1 = id(value1)
      if idValue1 in idDict:
        # print(275)
        skipComparison = True
      else:
        idDict[idValue1] = True
    if type2Match == "<class 'object'>":
      idValue2 = id(value2)
      if idValue2 in idDict:
        # print(282)
        skipComparison = True
      else:
        idDict[idValue2] = True  
    if skipComparison:
      # print(287, idValue1, idValue2)
      return rv
    # Match on each possible type and compare the two values as need be. If the
    # values are different, then build a difference object and return it to the
    # caller.
    # print('type1Original: ', type1Original)
    # print('type2Original: ', type2Original)
    # print('compCount 307: ', compCount.value, curPath)
    # print(316, type1Match)
    match type1Match:
      # Check for an Integer
      case "<class 'int'>":
        curPath += '/int'
        if value1 != value2:
          diffObj = HDLmDifference(curLevel, curPath, compCount, 'Integer values mismatch')
          diffList.append(diffObj)
          rv = False
      # Check for a Float    
      case "<class 'float'>":
        curPath += '/float'
        if value1 != value2:
          diffObj = HDLmDifference(curLevel, curPath, compCount, 'Float values mismatch')
          diffList.append(diffObj)
          rv = False
      # Check for a Complex number
      case "<class 'complex'>":
        curPath += '/complex'
        if value1 != value2:
          diffObj = HDLmDifference(curLevel, curPath, compCount, 'Complex numbers mismatch')
          diffList.append(diffObj)
          rv = False
      # Check for a String
      case "<class 'str'>":
        curPath += '/str'
        if value1 != value2:
          diffObj = HDLmDifference(curLevel, curPath, compCount, 'Strings mismatch')
          diffList.append(diffObj)
          rv = False
      # Check for a list
      case "<class 'list'>":
        curPath += '/list'
        rv = HDLmUtility.compareValuesUseEnumerate(value1, value2,         \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)   
      # Check for a tuple
      case "<class 'tuple'>":
        curPath += '/tuple'
        rv = HDLmUtility.compareValuesUseEnumerate(value1, value2,         \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)   
      # Check for a range
      case "<class 'range'>":
        curPath += '/range'
        rv = HDLmUtility.compareValuesUseEnumerate(value1, value2,         \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)   
      # Check for a dictionary
      case "<class 'dict'>":
        curPath += '/dict'
        rv = HDLmUtility.compareValuesUseItems(value1, value2,    \
                                               curLevel, curPath, \
                                               compCount, idDict, \
                                               diffList, kwargsObj)  
      # Check for an Object
      case "<class 'object'>":
        curPath += '/object'
        # Compare two objects. The differences are added to the list of differences. 
        # The level and path values are updated as needed by the low-level routine.
        rv = HDLmUtility.compareValuesObjects(value1, value2,    \
                                              curLevel, curPath, \
                                              compCount, idDict, \
                                              diffList, kwargsObj) 
        # Get the dictionaries for the two objects
        # value1Dict = value1.__dict__ 
        # value2Dict = value2.__dict__ 
        # rv = HDLmUtility.compareValuesUseItems(value1Dict, value2Dict, \
        #                                        curLevel, curPath,      \
        #                                        compCount, idDict,      \
        #                                        diffList, kwargsObj)
      # Check for a set
      case "<class 'set'>":
        curPath += '/set'
        value1List = list(value1)
        value2List = list(value2)
        rv = HDLmUtility.compareValuesUseEnumerate(value1List, value2List, \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)    
      # Check for a frozenset
      case "<class 'frozenset'>":
        curPath += '/frozenset'
        value1List = list(value1)
        value2List = list(value2)
        rv = HDLmUtility.compareValuesUseEnumerate(value1List, value2List, \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)    
      # Check for a boolean
      case "<class 'bool'>":
        curPath += '/bool'
        if value1 != value2:
          diffObj = HDLmDifference(curLevel, curPath, compCount, 'Boolean values mismatch')
          diffList.append(diffObj)
          rv = False 
     # Check for some bytes
      case "<class 'bytes'>":
        curPath += '/bytes'
        rv = HDLmUtility.compareValuesUseEnumerate(value1, value2,         \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)    
      # Check for a byte array
      case "<class 'bytearray'>":
        curPath += '/bytearray'
        rv = HDLmUtility.compareValuesUseEnumerate(value1, value2,         \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)     
      # Check for a memoryview
      case "<class 'memoryview'>":
        curPath += '/memoryview'
        rv = HDLmUtility.compareValuesUseEnumerate(value1, value2,         \
                                                   type1Match, type2Match, \
                                                   curLevel, curPath,      \
                                                   compCount, idDict,      \
                                                   diffList, kwargsObj)  
      # Check for a none value
      case "<class 'NoneType'>":
        curPath += '/NoneType'
        if value1 != value2:
          diffObj = HDLmDifference(curLevel, curPath, compCount, 'None values mismatch')
          diffList.append(diffObj)
          rv = False    
      # Check for a type value
      case "<class 'type'>":
        curPath += '/type'
        if value1 != value2:
          diffObj = HDLmDifference(curLevel, curPath, compCount, 'Type values mismatch')
          diffList.append(diffObj)
          rv = False 
      case _:
        curPath += '/unknown ' + str(type1Original)
        diffObj = HDLmDifference(curLevel, curPath, compCount, 'Unknown type in compareValuesLow:')
        diffList.append(diffObj)
        print('unknown type in compareValuesLow: ' + str(type1Original))
        rv = False
    return rv
  # This routine compares two objects for equality. What this means in practice,
  # is that properties of each object are compared to each other. Th routine is 
  # called by the low-level routine.
  #   
  # This routine returns a boolean value to the caller. The boolean value is 
  # True if the two objects are the same and False if the two objects are 
  # different. The level and path values are used to keep track of the 
  # current level of recursion and the current path in the object. The 
  # list of differences is used to return any differences found to the 
  # caller. The kwargsObj value is used to pass any keyword arguments from 
  # the high-level routine to this routine and on down to any lower-level routines.       
  @staticmethod
  def compareValuesObjects(value1, value2, curLevel, curPath, compCount, idDict, diffList, kwargsObj):
    # We assume that the values are the same until we find a difference. 
    # If we find a difference, then we will add a difference object to 
    # the list of differences. The difference object will have the current 
    # level, the current path, and a description of the difference. The 
    # level and path are used to help the caller understand where the
    # difference is in the object. The description is used to help the 
    # caller understand what the difference is.
    # dict1 = HDLmUtility.getDictFromObject(value1, kwargsObj)
    # dict2 = HDLmUtility.getDictFromObject(value2, kwargsObj)
    dict1 = value1.__dict__
    dict2 = value2.__dict__
    rv = True
    # Compare the two dictionaries. The differences are added to the list of differences. 
    # level and path values are updated as needed by the low-level routine.
    rv = HDLmUtility.compareValuesUseItems(dict1, dict2, curLevel, curPath, compCount, idDict, diffList, kwargsObj)
    return rv
  # This routine checks values that have sub-values (like lists, sets,
  # and bytes) for equality. This routine is called by the low-level routine.
  # This routine returns a boolean value to the caller. The boolean value is 
  # True if the two values are the same and False if the two values are 
  # different. The level and path values are used to keep track of the 
  # current level of recursion and the current path in the object. The 
  # list of differences is used to return any differences found to the 
  # caller. The kwargsObj value is used to pass any keyword arguments from 
  # the high-level routine to this routine and on down to any lower-level routines.
  @staticmethod
  def compareValuesUseEnumerate(value1, value2, type1, type2, curLevel, curPath, compCount, idDict, diffList, kwargsObj):
    # We assume that the values are the same until we find a difference. 
    # If we find a difference, then we will add a difference object to 
    # the list of differences. The difference object will have the current 
    # level, the current path, and a description of the difference. The 
    # level and path are used to help the caller understand where the
    # difference is in the object. The description is used to help the 
    # caller understand what the difference is.
    rv = True
    # Save the current path value. We will need it below to build the 
    # path value 
    curPathBase = curPath
    # Get the lengths of the two values
    value1Size = len(value1)
    value2Size = len(value2)
    # Check if the two values have different sizes. If they have different sizes, 
    # then we can just return a difference object to the caller.
    if value1Size != value2Size:
      diffObj = HDLmDifference(curLevel, curPath, compCount, 'Value Sizes mismatch')
      diffList.append(diffObj)      
      # print('curPath 472: ', curPath)
      # We can use the special list code only on lists
      if type(value1) is list or type1 == "<class 'list'>":
        HDLmUtility.compareValuesLists(value1, value2,    \
                                       curLevel, curPath, \
                                       compCount, idDict, \
                                       diffList, kwargsObj) 
      rv = False
      return rv
    # Call the low-level comparison routine to compare the two values. The differences
    # are added to the list of differences.
    for index, value1Entry in enumerate(value1):
      # print('534: ', index)
      # Build the path value for this entry 
      curPath = curPathBase + '/index ' + str(index)
      value2Entry = value2[index]
      rv = HDLmUtility.compareValuesLow(value1Entry, \
                                        value2Entry, \
                                        curLevel,    \
                                        curPath,     \
                                        compCount,   \
                                        idDict,      \
                                        diffList,    \
                                        kwargsObj)
      # Check if the values mismatch
      if rv == False:
        return rv
    return rv  
  # This routine checks values that have sub-values (like dicts) for 
  # equality. The routine is called by the low-level routine. The 
  # outine returns a boolean value to the caller. The boolean value is 
  # True if the two values are the same and False if the two values are 
  # different. The level and path values are used to keep track of the 
  # current level of recursion and the current path in the object. The 
  # list of differences is used to return any differences found to the 
  # caller. The kwargsObj value is used to pass any keyword arguments from 
  # the high-level routine to this routine and on down to any lower-level routines.
  @staticmethod
  def compareValuesUseItems(value1, value2, curLevel, curPath, compCount, idDict, diffList, kwargsObj):
    # We assume that the values are the same until we find a difference. 
    # If we find a difference, then we will add a difference object to 
    # the list of differences. The difference object will have the current 
    # level, the current path, and a description of the difference. The 
    # level and path are used to help the caller understand where the
    # difference is in the object. The description is used to help the 
    # caller understand what the difference is.
    rv = True
    # Save the current path value. We will need it below to build the 
    # path value 
    curPathBase = curPath
    # Get the lengths of the two values
    value1Size = len(value1)
    value2Size = len(value2)
    # Check if the two values have different sizes. If they have different sizes, 
    # then we can just return a difference object to the caller.
    if value1Size != value2Size:
      diffObj = HDLmDifference(curLevel, curPath, compCount, 'Value Sizes mismatch')
      diffList.append(diffObj)
      rv = False
      return rv
    # Call this routine recursively to compare the two values. The differences
    # are added to the list of differences.
    for key, value1Entry in value1.items():
      # print('585: ', key)
      # This code has been commented out for now. We may need it later. The code was 
      # used to check for a few special keys that we want to ignore. For example, 
      # we want to ignore the 'parent' key in Beautiful Soup objects. If these 
      # keys are not ignored, then recursion will occur and the routine will never
      # terminate and will probably cause a memory error. 
      #
      # A better solution to this problem is to check if the current object has 
      # already been processed. If the current object has already been processed, 
      # then we can skip processing it again.
      #
      # Check for a few special keys that we want to ignore. For example, 
      # we want to ignore the 'parent' key in Beautiful Soup objects. If
      # these keys are not ignored, then recursion will occur and the 
      # routine will never terminate.
      if key == 'parent'           or \
         key == 'parents'          or \
         key == 'next_element'     or \
         key == 'previous_element' or \
         key == 'next_sibling'     or \
         key == 'previous_sibling':
        # print('ignoring key: ', key, type(value1Entry))
        continue
      # print('key 471: ', key)
      # Build the path value for this entry 
      curPath = curPathBase + '/key ' + str(key)
      # See if the key from value1 is missing in value2. If the key is missing, 
      # then we can just return a difference object to the caller.
      if key not in value2:
        diffObj = HDLmDifference(curLevel, curPath, compCount, 'Key missing in value2')
        diffList.append(diffObj)
        rv = False
        return rv
      # Get the entry from value2 that corresponds to the key from value1. Then call
      # the low-level comparison routine recursively.
      value2Entry = value2[key]
      rv = HDLmUtility.compareValuesLow(value1Entry, \
                                        value2Entry, \
                                        curLevel,    \
                                        curPath,     \
                                        compCount,   \
                                        idDict,      \
                                        diffList,    \
                                        kwargsObj)
      # Check if the values mismatch
      if rv == False:
        return rv
    return rv
  # The method below converts whatever is passed to it, to
  # JSON. A special routine is provided for things that can
  # not be directly converted to JSON. Note that objects and
  # enums can not be directly converted to JSON. Also note 
  # that testing has shown that this code works fine for enums.
  # Testing has also shown that this code fails for complex 
  # numbers.
  @staticmethod
  def convertToJson(value):
    # Convert the value passed by the caller to JSON
    valueJson = json.dumps(value, default=HDLmUtility.convertToJsonSerialize)
    return valueJson
  # The method below is used to handle things that can not be
  # easily converted to JSON. In effect, this is an exit routine
  # for the main JSON conversion routine.
  @staticmethod
  def convertToJsonSerialize(value):
    # Get the type of the value passed to this routine
    typeStr = str(type(value))
    typeStr = typeStr[1:]
    typeStrList = typeStr.split()
    typeStrFirst = typeStrList[0]
    # Check for a enum value
    if typeStrFirst == 'enum':
      return str(value)
    # All other values are converted to a dictionary (for now)
    return value.__dict__  
  # Execute a command using Popen and return all of the values 
  @staticmethod
  def executeCommandPoGetRetCode(commandStr):
    # Run the command and get the return code. Some testing has
    # shown that the specification of powershell is absolutely
    # required. The flags force a detached process to be created.
    # The detached process continues to execute after the parent 
    # Python process exits. 
    flagsValue = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    retValues = subprocess.Popen(['powershell', commandStr], shell = True, creationflags = flagsValue)
    # Get the return code
    retCode = retValues.returncode
    return retValues
  # Execute a command using the PowerShell and return the return code 
  @staticmethod
  def executeCommandPsGetRetCode(commandStr):
    # Run the command and get the return code
    retValues = subprocess.run(['powershell', commandStr])
    # Get the return code
    retCode = retValues.returncode
    return retCode
  # Fix a few values of typeMatch. For example, we want to treat all 
  # soups (Beautiful Soup objects) as 'list's or 'object's, even if
  # they are different.
  @staticmethod
  def fixType(callType, curLevel, typeOriginal, typeMatch, typeUpdated):  
    # Fix a few values of typeOriginal. For example, we want to treat all 
    # soups (Beautiful Soup objects) as 'object's, even if they are different.
    # print(curLevel, ' ', 'typeOriginal: ', typeOriginal)
    if 'Comment' in typeOriginal:
      typeOrginal = typeOriginal
    if 'bs4.' in typeOriginal and not typeUpdated: 
      typeMatch = "<class 'object'>"
      if typeOriginal == "<class 'bs4.BeautifulSoup'>":
        typeMatch = "<class 'object'>"
      if 'List' in typeOriginal:
        typeMatch = "<class 'list'>"
        print(694, typeOriginal)
      if 'Value' in typeOriginal:
        typeMatch = "<class 'list'>"
        print(697, typeOriginal)
      typeUpdated = True
    return typeMatch, typeUpdated
  # Get the content string from the current configuation 
  @staticmethod
  def getContentString(): 
    # Get some values used to build the content string 
    companyPrefix = HDLmConfigInfo.getEntriesBridgeCompanyPrefix()
    contentType = HDLmGlobals.getActiveEditorType()
    contentTypeStr = HDLmUtility.getContentType(contentType)
    # In at least one important case, we need to change the editor
    # type here. The GUI editor or the GXE editor needs to share 
    # data with the main pass-through editor. This is accomplished
    # by changing the editor type here.
    #
    # Note that the GUI editor and/or the GXE editor is not used 
    # with Python. This code is provided for compatibility.
    if HDLmGlobals.getActiveEditorType() == HDLmEditorTypes.gem or \
       HDLmGlobals.getActiveEditorType() == HDLmEditorTypes.gxe:
      editorType = HDLmEditorTypes.passEnum
      contentTypeStr = HDLmUtility.getContentType(editorType)
    # In at least one important case, we need to change the editor
    # type here. The inline editors needs to share data with the main
    # pass-through editor. This is accomplished by changing the 
    # editor type here. 
    #
    # Note that the inline editors are not used with Python. 
    # This code is provided for compatibility.
    if HDLmGlobals.checkForInlineEditor():
      editorType = HDLmEditorTypes.passEnum
      contentTypeStr = HDLmUtility.getContentType(editorType)
    contentSuffix = HDLmConfigInfo.getEntriesBridgeContentSuffix()
    contentSuffixSystem = HDLmStateInfo.getSystemValue()
    contentSuffix += contentSuffixSystem
    # Add the prefix to the value. If the prefix is an empty string,
    # this step can be skipped. 
    valueModified = contentTypeStr
    if companyPrefix != '':
      valueModified = valueModified + '_' + companyPrefix
    # Add the suffix to the value. If the suffix is an empty string,
    # this step can be skipped. 
    if contentSuffix != '':
      valueModified = valueModified + '_' + contentSuffix
    # Return the content string 
    return valueModified
  # Get the current content type based on the current editor type. The 
  # returned value will always be a string. Note that this code goes to
  # some trouble to remove the 'Enum' (without the quotes) suffix if need
  # be.
  @staticmethod
  def getContentType(editorType):
    typeString = str(editorType)
    findIndx = typeString.find('.')
    if findIndx >= 0:
      typeString = typeString[findIndx+1:]
    if typeString.endswith('Enum'):
      typeLen = len(typeString)
      typeString = typeString[:typeLen-4]
    return typeString
  # Get the current working directory and return it to the caller
  @staticmethod
  def getCwd():
    cwdStr = os.getcwd() 
    return cwdStr
  # This routine gets a dictionary keys and values from an object. This routine always
  # works (even on Beautiful Soup objects). Note, that Beautiful Soup objects don't 
  # have a __dict__ attribute, so we can't just use the __dict__ attribute to get 
  # the keys and values. 
  @staticmethod
  def getDictFromObject(value, kwargsObj):
    # Create the empty dictionary to return to the caller
    rv = {}
    # Get the type of the value passed to this routine. We will use the type to 
    # determine how to get the keys and values from the object. 
    valueType = str(type(value))
    match valueType:
    # Special case code is needed for Beautiful Soup objects, because they don't have a 
    # __dict__ attribute. For Beautiful Soup objects, we will get the keys and values
    #  by using the dir() function to get a list of attributes and then using getattr() 
    # to get the value of each attribute. 
      case "<class 'bs4.BeautifulSoup'>":
        valueList= [item for item in dir(value) if ord(item[0:1]) >= 65 and ord(item[0:1]) <= 90]
        for valueListEntry in valueList:
          valueEntry = getattr(value, valueListEntry)
          rv[valueListEntry] = valueEntry         
    # For all other objects, we will just use the items()  method to get the 
    # keys and values 
      case _:
        # Build the dictionary by getting the keys and values from the object. The keys 
        # and values are added to the dictionary. Note that we use the items() method to 
        # get the keys and values. This works even for Beautiful Soup objects.
        for key, valueEntry in value.items():
          rv[key] = valueEntry
    # Return the dictionary to the caller
    return rv
  # The method below gets the files in a directory. The files
  # are returned to the caller in a list. The call must pass 
  # the path to the directory.  
  @staticmethod
  def getFileList(path):
    outList = []
    for root, dirs, files in os.walk(path):
      outList.extend(files)
    return outList
  # This method find the type of the value passed to it. The value must
  # be a valid JSON value. The type is returned to the caller as a string.
  # Note that some strings are considered to be objects. For example, 
  # a string that starts with a left curly brace is considered to be 
  # an object.
  @staticmethod
  def getJsonType(value):
    # Get the length of the value passed by the caller
    valueLen = len(str(value))
    # Get the type of the value passed by the caller
    typeStr = str(type(value))
    # Check for a string that is actually a number, object, array,
    # boolean value, or null value. If none of these special cases  
    # apply, then the value is just a string. 
    if typeStr == "<class 'str'>":
      # Check for a string that is actually a number
      try:
        valueFloat = float(value)
        return 'number'
      except:
        pass
      # Check for a string that is actually an object
      if valueLen >= 2 and \
        value[0] == '{' and \
        value[valueLen - 1] == '}':
        return 'object'
      # Check for a string that is actually an array
      if valueLen >= 2 and \
        value[0] == '[' and \
        value[valueLen - 1] == ']': 
        return 'array'
      # Check for a string that is actually a boolean value
      if value == 'true' or value == 'false':
        return 'boolean'
      # Check for a string that is actually a null value
      if value == 'null':
        return 'null'
      return 'string'
    if typeStr == "<class 'int'>":
      return 'number'
    if typeStr == "<class 'float'>":
      return 'number'
    if typeStr == "<class 'object'>":
      return 'object'
    if typeStr == "<class 'list'>":
      return 'array'
    if typeStr == "<class 'bool'>":
      return 'boolean'
    if typeStr == "<class 'noneType'>":
      return 'null'
    if typeStr == "<class 'dict'>":
      return 'object'
    errorText = f'Value passed to getJsonType has unknown type ({typeStr})'
    HDLmAssert(False, errorText)
    return ''
  # The method below gets the next number from a list of 
  # numbers. If the list is empty, this routine will return
  # one. If the list has a gap, this routine will return the
  # first number from the gap. For example, if the list has
  # [1, 2, 4, 5], this routine will return 3. If the list has
  # no gaps, then this routine will return a value that is one
  # higher than the highest number in the list. For example, if
  # the list has [1, 2, 3, 4], then this routine will return 5.
  # Note that if the list is missing one, then the value of one
  # will be returned. For example, if the list has [2, 3, 4],
  # then this routine will return one. 
  @staticmethod
  def getNextInteger(integerList):
    # Make sure the argument passed by the caller is an array 
    if str(type(integerList)) != "<class 'list'>": 
      errorText = 'Integer list value passed to getNextInteger method is not a list'
      HDLmAssert(False, errorText)
    integerListLen = len(integerList)
    # Check if the existing integer list is empty. Just return
    # one in this case. 
    if integerListLen == 0:
      return 1
    # Check if the number one is in the list. If the number one
    # is not in the list, return a one to the caller. 
    if 1 not in integerList:
      return 1
    # Check each entry in the list passed by the caller. We may
    # find a gap in the list. 
    for i in range(0, integerListLen): 
      # Get the current value and calculate the next 
      # value. See if the next value is missing from the
      # list. If the next value is missing, then we can
      # return the next value to the caller. 
      currentValue = integerList[i]
      nextValue = currentValue + 1
      if nextValue not in integerList:
        return nextValue 
    return integerListLen + 1 
  # The next method takes an input URL and extracts the path value
  # from it. The path value string is returned to the caller. The 
  # path value string does not include the protocol, the host name,
  # or the port number (if any). The path value string also excludes
  # the URL fragment (if any) and the URL search value (if any).
  # For example, the path value part of 
  # https://www.oneworldobservatory.com/en-US/buy-tickets?q=123
  # is 
  # /en-US/buy-tickets 
  @staticmethod
  def getPathString(urlStr):
    # Make sure the argument passed by the caller is a string 
    if str(type(urlStr)) != "<class 'str'>":
      errorText = f'URL value passed to getPathString is not a string'
      HDLmAssert(False, errorText)
    # Remove the protocol (if any), the host name (if any), and 
    # the port number (if any) from the URL string 
    urlStr = HDLmUtility.removeHost(urlStr)
    # Remove the fragment (if any) from the URL string 
    indexOf = HDLmString.lastFindOf(urlStr, '#')
    if indexOf >= 0:
      urlStr = urlStr[0:indexOf]
    # Remove the search value (if any) from the URL string 
    indexOf = HDLmString.lastFindOf(urlStr, '?')
    if indexOf >= 0:
      urlStr = urlStr.substr[0:indexOf]
    return urlStr
  # The method below get the perceptual hash value for an 
  # image. At least for now, the image is specified by a 
  # URL value. The caller provides the URL value and the 
  # rountine below returns a string that will eventually
  # be converted to a 64-bit (in hexadecimal) perceptual 
  # hash value.
  @staticmethod 
  def getPerceptualHash(urlStr):
    hdlmPlusSign = HDLmDefines.getString('HDLMPLUSSIGN')
    newStr = urlStr.replace('+', hdlmPlusSign)
    URL = HDLmConfigInfo.getEntriesBridgeod() + "://" + \
      HDLmConfigInfo.getServerName() + "/"                        + \
      HDLmConfigInfo.getPHashName()
    userid = HDLmConfigInfo.getEntriesBridgeUserid()
    password = HDLmConfigInfo.getEntriesBridgePassword()
    requestAJAXAsyncTrue = True    
    newString = HDLmUtility.runAJAX('URL', requestAJAXAsyncTrue, URL, \
                                 userid, password, 'post', newStr)
    return newString 
  # The method below determines Electron JS is active or not.
  # Electron JS is never active under Python.
  @staticmethod
  def isElectron():
    # Electron is never active under Python
    return False
  # Return a boolean showing if we are running under Windows
  @staticmethod
  def isWindows():
    curPlatform = sys.platform
    return curPlatform.startswith('win')
  # Read an input file and return a list of lines
  @staticmethod
  def readInputFile(fileName, encodingStr = 'UTF-8'):
    rv = []
    try:
      with open(fileName, 'r', encoding = encodingStr) as file:
        for line in file:
          line = HDLmString.removeSuffix(line, '\n')
          rv.append(line)
    except IOError as e:
      print('File ({}) did not open'.format(fileName) + '\n  ' + str(e))
      raise
    except Exception as e:
      print('File ({}) caused exception'.format(fileName) + '\n  ' + str(e))
      raise
    return rv
  # Read all of the files in the list passed by the caller.
  # Create an object for each file.
  @staticmethod
  def readFiles(fileNames):
    outFiles = []
    # Handle each file
    for fileName in fileNames:
      # Read the file from the file system
      lineList = HDLmUtility.readInputFile(fileName, 'iso-8859-1')
      fileInstance = HDLmFileObj(fileName, lineList)
      # Add the file object to the list of file objects
      outFiles.append(fileInstance)
    return outFiles  
  # The next routine takes an input URL and removes the protocol
  # and the host name from it (if they are present). The returned
  # value is the path string followed by the search string followed
  # by the fragment string. Note that the host name (which is removed)
  # includes the port number, if any. 
  @staticmethod
  def removeHost(urlStr):
    # print('in HDLmUtility.removeHost') 
    # print(urlStr) 
    # Make sure the argument is a string 
    if str(type(urlStr)) != "<class 'str'>":
      errorText = f'URL value passed to removeHost is not a string'
      HDLmAssert(False, errorText)
    # Check if the passed URL string has a colon in it. If it does
    # not have a colon or the colon is in the wrong place, then we
    # can just return the input string to the caller. 
    indexOfColon = urlStr.find(':')
    if indexOfColon < 0 or \
       indexOfColon > 6:
      return urlStr
    # Look for two forward slashes in the URL 
    doubleSlashPosition = urlStr.find('//')
    if doubleSlashPosition < 0:
      errorText = f'URL value passed to removeHost does not have two forward slashes'
      HDLmAssert(False, errorText)
    modifiedUrlStr = urlStr[doubleSlashPosition + 2]
    # print('In HDLmUtility.removeHost') 
    # print('(' + modifiedUrlStr + ')') 
    #
    # Look for one forward slash in the URL. This will not always work.
    # In some cases, we just have a domain name at this point, not 
    # followed by a slash character. 
    firstSlashIndex = modifiedUrlStr.find('/')
    firstQueryIndex = modifiedUrlStr.find('?')
    firstPoundIndex = modifiedUrlStr.find('#')
    lowestIndex = -1
    if firstSlashIndex >= 0 and \
       (lowestIndex == -1 or firstSlashIndex < lowestIndex):
      lowestIndex = firstSlashIndex 
    if firstQueryIndex >= 0 and \
       (lowestIndex == -1 or firstQueryIndex < lowestIndex):
      lowestIndex = firstQueryIndex 
    if firstPoundIndex >= 0 and \
       (lowestIndex == -1 or firstPoundIndex < lowestIndex):
      lowestIndex = firstPoundIndex 
    # Check if we found something to terminate the host name (and possible)
    # port number. If not, then nothing actually follows the host name (and
    # possible) port number.
    if lowestIndex < 0:
      # errorText = f'URL value passed to removeHost does not have anything to terminate the host name' 
      # HDLmAssert(False, errorText) 
      pathQueryFragStr = ''
    else:
      pathQueryFragS= modifiedUrlStr[lowestIndex:]
    # Get the part of the URL after the protocol, host name,
    # and port number 
    if lowestIndex >= 0:
      rv = urlStr[lowestIndex:]
      # print('(' + rv + ')') 
    # print('(' + pathQueryFragStr + ')') 
    return pathQueryFragStr
  # Build and send an AJAX request. We would really like to actually
  # run the AJAX request here (in some cases). However, we must invoke 
  # a proxy instead (in some cases). This is a SOP/CORS problem. The proxy
  # is always invoked using POST. However, a value is passed to the proxy
  # telling the proxy if it should use GET or POST. The type value (below)
  # is passed to the proxy to control the type of the final HTTP request.
  #
  # The proxy is a program that can use HTTP as need be. Because the
  # program runs on the server side, it is not subject to the SOP/CORS 
  # restrictions, that JavaScript in a browser is subject to.
  #     
  # The caller must pass an asynchronous value which is either True 
  # or False. This routine will always return an actual string value 
  # for the caller to use. In the Python environemnt (and elsewhere)
  # the asynchronous value is required and ignored.
  #
  # This routine returns a list (two) of values. The first
  # value is binary and must be decoded to get a string.
  #
  # This is not the real run AJAX routine. This is a copy from HDLmAJAX.
  # A copy is provided here to avoid circular Python import problems.
  @staticmethod
  def runAJAX(requestType, requestAsync,   
              URLStr = '',                 
              userid = '', password = '', 
              type = 'get',                
              extraInfo = ''):
    # print('In HDLMUtility.runAJAX')
    # print(requestType)
    # print(URLStr)
    # print(userid) 
    # print(password) 
    # print(type) 
    # print(extraInfo) 
    bypassProxy = False 
    # Get the name of the server used to handle some requests 
    serverName = HDLmConfigInfo.getServerName()
    # Check if we can bypass the proxy. This will be true in some
    # cases. We can bypass the proxy if the current request can be
    # handled by the server, without going through a proxy. 
    partialPath = HDLmConfigInfo.getEntriesBridgePartialPath()
    pHashPath = HDLmConfigInfo.getPHashName()
    # Check if the URL string matches one of the URLs that can 
    # be sent directly to the server. In other words, this type
    # of request can always bypass the proxy.
    matchingUrl = False 
    if URLStr.startswith('https://' + serverName + '/' + partialPath + '/') or \
       URLStr.startswith('https://' + serverName + '/' + pHashPath):
      matchingUrl = True 
    if requestType == 'URL' and \
       matchingUrl == True:
      bypassProxy = True 
    # We may be running in an Electron JS environment or the extension
    # window environment. In either of these environments, we don't need 
    # to use (can't use) a proxy to send HTTP(s) requests. They can be 
    # sent directly from this code. As a consequence, the actual HTTP(S) 
    # request must be built below. 
    # 
    # Note that if Python is active, we will never be in an extension
    # window and Electron JS will never be active. However, we may 
    # still want to send the request directly to a server.
    #
    # The underlying idea is that in a few environments, we can send
    # the request directly. However, in other environments, we must
    # send the request to a proxy server which will forward the
    # request as need be. This is actually a SOP/CORS problem. 
    # print('s1') 
    # print(isElectron()) 
    # print(HDLmGlobals.checkActiveExtensionWindow()) 
    if bypassProxy == True             or \
       HDLmUtility.isElectron()        or \
       HDLmGlobals.checkActiveExtensionWindow(): 
      # print('s2') 
      buffer = BytesIO()
      c = pycurl.Curl()
      c.setopt(c.URL, URLStr)
      c.setopt(c.WRITEDATA, buffer)
      # Specify a set of certificates for Windows
      if HDLmUtility.isWindows(): 
        c.setopt(c.CAINFO, glbCertifi)
      # Check if we are handling a 'post' (without the quotes) request.
      # Some special code is needed for posts.
      if type == 'post':
        c.setopt(pycurl.HTTPHEADER, ['Accept:application/json',
                                     'Content-Type:application/json'])
        c.setopt(pycurl.POST, 1)
        # extraInfo = urllib.parse.quote(extraInfo, safe='')
        c.setopt(pycurl.POSTFIELDS, extraInfo)
      # Set the userid and password, if need be
      if userid   != None and \
         userid   != ''   and \
         password != None and \
         password != '':
        userPass = userid + ':' + password
        c.setopt(c.USERPWD, userPass)
      # Actually send the URL 
      c.perform()
      responseCode = c.getinfo(c.RESPONSE_CODE)
      c.close()
      body = buffer.getvalue()
      return [body, responseCode]  
  # The method below sets the error text field in the footer. The error
  # text value passed by the caller may, or may not, be empty. The error 
  # text field can be cleared by having the caller pass an empty string
  # to this routine. 
  #
  # The footer does not exist in the Python environment
  @staticmethod
  def setErrorText(errorStr):
    # Make sure the argument is a string 
    if type(errorStr) is not str:
      errorText = f'Error value passed to setErrorText is not a string'
      HDLmAssert(False, errorText)
    # We don't have a footer in the Python environment
    # $("#footer").text(errorStr) 
  # This method shows one value. The value can be of any type, including 
  # lists, dicts, sets, and objects. Of course, the value can be nested 
  # to any level, as well. 
  #
  # This is the high-level routine. The low-level routine is responsible 
  # for the actual display (show). In some cases (many) the process is 
  # recursive. The level and path values are used to keep track of the 
  # current level of recursion and the current path in the object. 
  @staticmethod
  def showValue(passedValue, **kwargs):
    # Intialize values for the level and path and the show counter and the ID dictionary. 
    # The level and path are used to keep track of the current level of recursion 
    # and the current path in the object. The show counter is used to keep track 
    # of the number of displays (shows) made. The show counter is actually a 
    # mutable value that is passed to the low-level routine. The low-level routine
    # updates the show counter as it displays values. The caller can use
    # the show counter to get an idea of how much work was done by the 
    # show routine. The ID dictionary is used to keep track of what objects
    # have already been processed.
    curLevel = 0
    curPath = ''
    showCount = c_int32(0)
    idDict = {}
    # Convert the keyword arguments passed by the caller to a object
    # that can be passed to the low-level routine. 
    kwargsObj = {}      
    for key, value in kwargs.items():
      kwargsObj[key] = value
    # Call the low-level routine to show one value
    HDLmUtility.showValueLow(None, passedValue, curLevel, curPath, showCount, idDict, kwargsObj)    
    return
  # This is the low-level routine that does the actual display (show). The 
  # caller should not call this routine directly. The caller should call 
  # the high-level routine instead. This is a recursive routine that calls
  # itself, as need be. The level and path values are used to keep track of
  # the current level of recursion and the current path in the object.
  @staticmethod
  def showValueLow(nameOfValue, value, curLevel, curPath, showCount, idDict, kwargsObj):
    # The level is always incremented at the beginning of this routine. 
    # The level is used to determine the level of recursion and how much 
    # indentation to use when displaying a value. 
    curLevel += 1
    # The number of displays (shows) is incremented at the beginning of this routine. 
    # The display (show) counter is used to keep track of the number of displays (shows) 
    # done. The caller can use the display counter to get an idea of how much work was 
    # done by the display routine.
    showCount.value += 1
    # Show that type has not yet been updated
    typeUpdated = False
    # Get the type of each value passed by the caller. The type is used 
    # to determine how to show the value.  
    typeOriginal = str(type(value)) 
    typeMatch = typeOriginal
    # Fix a few values of typeMatch. For example, we want to treat all 
    # soups (Beautiful Soup objects) as 'list's or 'object's, even if
    # they are different.
    callerType = 'Show'
    typeMatch, typeUpdated = HDLmUtility.fixType(callerType, curLevel, typeOriginal, typeMatch, typeUpdated)
    # Check if we already processed an object. The current object is skipped if 
    # we already processed it. This is done to avoid infinite recursion. The ID
    # dictionary is used to keep track of what objects have already been processed.
    #
    # This code is different than the compare code, because we check many types here,
    # not just objects. We check for dicts, lists, tuples, sets, and frozensets, as 
    # well as objects.
    skipDisplay = False
    if typeMatch == "<class 'object'>"    or \
       typeMatch == "<class 'dict'>"      or \
       typeMatch == "<class 'list'>"      or \
       typeMatch == "<class 'tuple'>"     or \
       typeMatch == "<class 'set'>"       or \
       typeMatch == "<class 'frozenset'>":
      idValue = id(value)
      if idValue in idDict:
        skipDisplay= True
      else:
        idDict[idValue] = True 
    if skipDisplay:
      return 
    # Match on each possible type and show a value, as need be. 
    match typeMatch:
      # Check for an Integer
      case "<class 'int'>":
        curPath += '/int'
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
      # Check for a Float    
      case "<class 'float'>":
        curPath += '/float'
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
      # Check for a Complex number
      case "<class 'complex'>":
        curPath += '/complex'
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
      # Check for a String
      case "<class 'str'>":
        curPath += '/str'
        if value == 'dropzone':
          value = value
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
      # Check for a list
      case "<class 'list'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/list'
        HDLmUtility.showValueUseEnumerate(nameOfValue, value, \
                                          curLevel, curPath,  \
                                          showCount, idDict,  
                                          kwargsObj)   
      # Check for a tuple
      case "<class 'tuple'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/tuple'
        HDLmUtility.showValueUseEnumerate(nameOfValue, value, \
                                          curLevel, curPath,  \
                                          showCount, idDict,  \
                                          kwargsObj)   
      # Check for a range
      case "<class 'range'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/range'
        HDLmUtility.showValueUseEnumerate(nameOfValue, value, \
                                          curLevel, curPath,  \
                                          showCount, idDict,  \
                                          kwargsObj)    
      # Check for a dictionary
      case "<class 'dict'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/dict'
        HDLmUtility.showValueUseItems(nameOfValue, value, \
                                      curLevel, curPath,  \
                                      showCount, idDict,  \
                                      kwargsObj)  
      # Check for an Object
      case "<class 'object'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/object'
        # Get the dictionary for the object. Simply using the __dict__ attribute 
        # does not work for some objects (for example, Beautiful Soup objects). 
        # The routine below gets the dictionary keys and values from an object. 
        # valueDict = HDLmUtility.getDictFromObject(value, kwargsObj)
        # valueDict = value.__dict__
        # HDLmUtility.showValueUseItems(nameOfValue, valueDict, \
        #                               curLevel, curPath,      \
        #                               showCount, idDict,      \
        #                               kwargsObj) 
        HDLmUtility.showValueObject(nameOfValue, value, \
                                    curLevel, curPath,  \
                                    showCount, idDict,  \
                                    kwargsObj)
      # Check for a set
      case "<class 'set'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/set'
        valueList = list(value) 
        HDLmUtility.showValueUseEnumerate(nameOfValue, valueList, \
                                          curLevel, curPath,      \
                                          showCount, idDict,      \
                                          kwargsObj)    
      # Check for a frozenset
      case "<class 'frozenset'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/frozenset'
        valueList = list(value)
        HDLmUtility.showValueUseEnumerate(nameOfValue, valueList, \
                                          curLevel, curPath,      \
                                          showCount, idDict,      \
                                          kwargsObj)    
      # Check for a boolean
      case "<class 'bool'>":
        curPath += '/bool'
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
      # Check for some bytes
      case "<class 'bytes'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/bytes'
        HDLmUtility.showValueUseEnumerate(nameOfValue, value, \
                                          curLevel, curPath,  \
                                          showCount, idDict,  \
                                          kwargsObj)    
      # Check for a byte array
      case "<class 'bytearray'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/bytearray'
        HDLmUtility.showValueUseEnumerate(nameOfValue, value, \
                                          curLevel, curPath,  \
                                          showCount, idDict,  \
                                          kwargsObj)     
      # Check for a memoryview
      case "<class 'memoryview'>":
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
        curPath += '/memoryview'
        HDLmUtility.showValueUseEnumerate(nameOfValue, value, \
                                          curLevel, curPath,  \
                                          showCount, idDict,  \
                                          kwargsObj)  
      # Check for a none value
      case "<class 'NoneType'>":
        curPath += '/NoneType'
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
      # Check for a type value
      case "<class 'type'>":
        curPath += '/type'
        HDLmUtility.showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj)
      case _:
        curPath += '/unknown ' + str(typeOriginal)
    return
  # This routine show values that have sub-values (like dicts) for 
  # equality. The routine is called by the low-level routine. The level
  # and path values are used to keep track of the # current level of 
  # recursion and the current path in the object. The kwargsObj value 
  # is used to pass any keyword arguments from the high-level routine 
  # to this routine and on down to any lower-level routines.
  @staticmethod
  def showValueObject(nameOfValue, value, curLevel, curPath, showCount, idDict, kwargsObj):
    # Save the current path value. We will need it below to build the 
    # path value 
    curPathBase = curPath
    # Call this routine recursively to show a value  
    for key, valueEntry in value.__dict__.items():
      # Skip a few special keys that cause recursion problems. If we 
      # try to follow these keys, we will get infinite recursion.
      if key == 'next_element'     or \
         key == 'previous_element' or \
         key == 'next_sibling'     or \
         key == 'previous_sibling' or \
         key == 'parent'           or \
         key == 'parents':
        # print('ignoring key: ', key, type(valueEntry))
        continue
      # Build the path value for this entry 
      curPath = curPathBase + '/key ' + str(key)   
      # print(1271, curLevel, curPath, 'key is ' + str(key), 'valueEntry is ' + str(valueEntry))
      HDLmUtility.showValueLow(str(key),    \
                               valueEntry,  \
                               curLevel,    \
                               curPath,     \
                               showCount,   \
                               idDict,      \
                               kwargsObj)    
    return
  # This routine prints out exactly one value. Of course, the value is  
  # indented as need be. The kwargsObj value is used to pass any keyword
  # arguments from the high-level routine to this routine.
  @staticmethod
  def showValuePrint(nameOfValue, value, curLevel, curPath, kwargsObj):
    indentStr = '  ' * (curLevel - 1)
    if curLevel == 8:
      curLevel = curLevel
    # print(1234, curPath)
    # Check if the caller passed a name for the value. If so, show the 
    # name of the value. If not, just show the value.
    if nameOfValue != None:
      nameOfValueStr = " '" + nameOfValue + "'"
    else:
      nameOfValueStr = ''
    # Build the value string. The value string may or may not be put in 
    # quotes, as need be. For example, strings are put in quotes, but
    # numbers are not. The value string is truncated to 40 characters, if
    # need be.
    valueStr = HDLmString.truncate(str(value), 40)
    if str(type(value)) == "<class 'str'>":
      valueStr = "'" + valueStr + "'"
    valueStr = ' ' + valueStr
    # Display the value type, the value name (if any), and the value itself.
    # The value is truncated to 40 characters, if need be.
    print(indentStr + '|' + str(type(value)) + nameOfValueStr + valueStr)
    return
  # This routine shows values that have sub-values (like lists, sets,
  # and bytes). This routine is called by the low-level routine. 
  # The level and path values are used to keep track of the 
  # current level of recursion and the current path in the object. 
  # The kwargsObj value is used to pass any keyword arguments from 
  # the high-level routine to this routine and on down to any lower-level
  # routines.
  @staticmethod
  def showValueUseEnumerate(nameOfValue, value, curLevel, curPath, showCount, idDict, kwargsObj):
    # Save the current path value. We will need it below to build the 
    # path value 
    curPathBase = curPath
    # Show the value passed by the caller. This is just to show the
    # value of the list, set, or bytes. The individual entries in the
    # list, set, or bytes will be shown below.
    # HDLmUtility.showValueLow(str(value), \
    #                          curLevel,   \
    #                          curPath,    \
    #                          showCount,  \
    #                          idDict,     \
    #                          kwargsObj)    
    # Call the low-level display (show) routine to show each value
    # in the list, set, or bytes. The enumerate function is used to 
    # get both the index and the value for each entry.
    for index, valueEntry in enumerate(value):
      # Build the path value for this entry 
      curPath = curPathBase + '/index ' + str(index) 
      curNameOfValue = 'index ' + str(index)
      HDLmUtility.showValueLow(curNameOfValue, \
                               valueEntry,     \
                               curLevel,       \
                               curPath,        \
                               showCount,      \
                               idDict,         \
                               kwargsObj)
    return  
  # This routine show values that have sub-values (like dicts) for 
  # equality. The routine is called by the low-level routine. The level
  # and path values are used to keep track of the # current level of 
  # recursion and the current path in the object. The kwargsObj value 
  # is used to pass any keyword arguments from the high-level routine 
  # to this routine and on down to any lower-level routines.
  @staticmethod
  def showValueUseItems(nameOfValue, value, curLevel, curPath, showCount, idDict, kwargsObj):
    # Save the current path value. We will need it below to build the 
    # path value 
    curPathBase = curPath
    # Show the value passed by the caller. This is just to show the
    # value of the dict or object. The individual entries in the
    # dict or object will be shown below.
    # HDLmUtility.showValueLow(str(value), \
    #                          curLevel,   \
    #                          curPath,    \
    #                          showCount,  \
    #                          idDict,     \
    #                          kwargsObj)  
    # Call this routine recursively to show a value  
    for key, valueEntry in value.items():
      # Skip a few special keys that cause recursion problems. If we 
      # try to follow these keys, we will get infinite recursion.
      if key == 'next_element'     or \
         key == 'previous_element' or \
         key == 'next_sibling'     or \
         key == 'previous_sibling' or \
         key == 'parent'           or \
         key == 'parents':
        # print('ignoring key: ', key, type(valueEntry))
        continue
      # Build the path value for this entry 
      curPath = curPathBase + '/key ' + str(key)   
      # print(1271, curLevel, curPath, 'key is ' + str(key), 'valueEntry is ' + str(valueEntry))
      HDLmUtility.showValueLow(str(key),    \
                               valueEntry,  \
                               curLevel,    \
                               curPath,     \
                               showCount,   \
                               idDict,      \
                               kwargsObj)    
    return
  # This method tries to update a JSON string with a new value. The caller
  # passes the old JSON string and the update values. This routine converts
  # the JSON string to an object and then updates the object. The object is
  # then converted back to a JSON string.  
  @staticmethod
  def updateJsonStr(jsonStr, keyStr, valueStr):
    # print('In HDLmUtility.updateJsonStr')
    # print(jsonStr, keyStr, valueStr)
    # Check the JSON string passed the caller  
    if jsonStr == None:
      jsonStr = '{}'
    # Convert the JSON string back to an object so we can add the key
    # and the value for the key  
    jsonObj = json.loads(jsonStr)
    jsonObj[keyStr] = valueStr
    # print(jsonObj)
    jsonStr = json.dumps(jsonObj)
    # print(jsonStr, keyStr, valueStr)
    return jsonStr           
  # Write an output file from a list of lines
  @staticmethod
  def writeOutputFile(data, name):
    # Just create the file  
    with open(name, 'w', encoding='utf-8') as f:
      count = 0
      for line in data:
        if count > 0:
          line = '\n' + line
        f.write(line)
        count += 1
  # Write all of the files in the list passed by the caller
  @staticmethod
  def writeOutputFiles(fileList):
    # Handle each output file
    for fileEntry in fileList:
      fileName = fileEntry.getFileName()
      data = fileEntry.getLines()
      HDLmUtility.writeOutputFile(data, fileName)
    return  