# Each instance of this class represents one mutable inieger. Instances 
# of this class can definitely be created. 

class MutableInt(int, object):
  # The __init__ method creates an instance of the class
  def __init__(self, initialValue):
    # The initial value of the mutable integer is passed by 
    # the caller
    self.value = initialValue
  # Provide a user-friendly print/str function. Note that 
  # user-friendly print/str function returns the current
  # value of the mutable integer. 
  def __str__(self): 
   return f"{self.value}"
  # Get the current mutable integer value and return it to the caller
  def getValue(self):
    return self.value
  # Set the updated value of the mutable integer
  def set(self, updatedValue):
    self.value = updatedValue