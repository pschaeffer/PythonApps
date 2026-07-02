# Each instane of this class has all of the information about
# one difference between two values. 

class HDLmDifference(object):
  # The __init__ method creates an instance of the class      
  def __init__(self, level, path, count, message):
    # The level is the level of recursion. The value is an integer 
    # that starts at 1 (not zero) and is incremented for each
    # level of recursion.
    self.level = level
    # The path (a string) is the set of keys that lead to the value that is different.
    # The value is a string that is built up as the recursion proceeds. It 
    # starts as an empty string and is built up from scratch as the recursion 
    # proceeds. It is built up by appending the current keys to the path.
    self.path = path
    # The message is a string that describes the difference. It is provided by the 
    # caller. 
    self.message = message
    # The count is an integer that represents the number of comparisons that have been 
    # done so far. It is provided by the caller and is incremented for each comparison.
    self.count = count