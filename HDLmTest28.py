from   HDLmMutableInt  import *
import os
import time

glbDebug = True
glbWorkPath = '../../../../../HeadlampJetty/workspace-4.33.0/ProxyServerA/src/com/headlamp' 

# Create and test one mutable integer. This code is taken from the github usage notes
# for 'Python Mutable Integer package, a subclass of int' (without the quotes). The 
# gibhub class can not be installed. Hence, this code. 
def createAndTest():
  foo = MutableInt(10)
  print(foo)
  print(isinstance(foo, int))  
  # check type
  isinstance(foo,int)
  # copy the variable
  bar = foo
  # change the value of foo to 11
  foo.set(11)
  # check both variables are updated
  print(foo, bar)
  return  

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
  # Create and test one mutable integer
  createAndTest();
  # Collect some ending time values 
  cpuTimeEnd = time.process_time()
  wallTimeEnd = time.time()
  # Show how long this took
  print('CPU    ', cpuTimeEnd - cpuTimeStart)
  print('Elapsed', wallTimeEnd - wallTimeStart)

# Actual starting point
if __name__ == "__main__":
  main()