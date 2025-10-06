IF YOU'RE GETTING COULDN'T OPEN FILE EXCEPTION
- After installing pcb-tools librairy go to its folder
- Find folder named "gerber"
- In "gerber" find common.py
- In common.py, you will find function called read(filename)
- Make sure the "with open()" statement looks like this "with open(filename, 'r') as f:"