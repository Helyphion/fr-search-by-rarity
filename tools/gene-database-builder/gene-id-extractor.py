import json


# set up structure of output JSON (not the most concise but it'll do for this purpose)
outputDict = { "primary": {}, "secondary": {}, "tertiary": {} }

outputDict["primary"]["common"] = {}
outputDict["primary"]["uncommon"] = {}
outputDict["primary"]["limited"] = {}
outputDict["primary"]["rare"] = {}

outputDict["secondary"]["common"] = {}
outputDict["secondary"]["uncommon"] = {}
outputDict["secondary"]["limited"] = {}
outputDict["secondary"]["rare"] = {}

outputDict["tertiary"]["common"] = {}
outputDict["tertiary"]["uncommon"] = {}
outputDict["tertiary"]["limited"] = {}
outputDict["tertiary"]["rare"] = {}


with open("raw-data/all-genes-rarities.txt", "r") as file:
    allGenesPlaintextFile = file.read().splitlines()

geneNames = []

for x in allGenesPlaintextFile:
    # filters out the stuff from the plaintext file that is not gene names
    if not x.isupper() and x != "":
        geneNames.append( x.lower().split(", ") )
# list contain 12 lists of gene names, first list is primary-common, second is primary-uncommon, and so on


# adds gene names to the JSON (once again janky, but good enough for now)
geneSlots = ["primary", "secondary", "tertiary"]
rarities = ["common", "uncommon", "limited", "rare"]
slot = 0
rar = 0
for x in geneNames:
    for y in x:
        outputDict[geneSlots[slot]][rarities[rar]][y] = {}
    rar += 1
    # cycles thru the 4 rarities, once at the end of that, resets to first rarity, and switches gene slot
    if rar == 4:
        rar = 0
        slot += 1
# this does rely on there being exactly 12 lines of gene data in the plaintext file to work correctly, just keep that in mind


def cleanUpInputFile(path):
    with open(path, "r") as file:
        fileContents = file.read().splitlines()

    cleanedFile = ""

    for line in fileContents:
        if "selected" in line:
            cleanedFile += line.strip().replace('selected="selected" ', '') + "\n"
        else:
            cleanedFile += line.strip() + "\n"
    
    with open(path, "w") as file:
        file.write(cleanedFile[:-1])


def addGeneIDs(slot, geneList):
    rar = 0
    geneBreed = geneName = geneId = ""

    for line in geneList:
        # this annoys me but I couldn't find a more concise way..
        if line and all(x not in line for x in ("</", "<select", "Basic", "<div")):
            
            if "<option" in line:
                # extracts just the ID from longer HTML string
                geneId = int(line.split('"')[1])
            elif line.istitle():  # bit funny, but it should work to catch all the HTML tags etc (can't go by .isalpha() because of parentheses & spaces)
                geneName = line.split("(")[0].strip().lower()
                try:
                    geneBreed = line.split("(")[1][:-1].lower()  # :-1 for trimming off the ) at the end
                except:
                    geneBreed = "modern"  # if there's no second part, just sets modern
            else:
                print(f"cannot parse this line of the {slot} genes file:\n{line}")


            if geneBreed and geneName and geneId:
                # cycles through rarities to find the entry of the given gene
                for y in range(4):
                    if geneName in outputDict[slot][rarities[rar]]:
                        outputDict[slot][rarities[rar]][geneName][geneBreed] = geneId   # I just pray that I never have to touch this again
                        break
                    elif rar < 3:
                        rar += 1
                    # notifies if a gene from the html input file couldn't be matched to any rarity
                    else:
                        print(f'{slot} gene "{geneName}" ({geneBreed}) could not be assigned to a rarity. did you add it to all-genes-rarities.txt?')

                rar = 0
                geneBreed = geneName = geneId = ""


def hoistModern():
    reorderedDict = {}

    for slot, rarities in outputDict.items():
        for rarity, genes in rarities.items():
            for gene, breeds in genes.items():

                if "modern" in breeds:
                    reorderedDict = {"modern": breeds["modern"]}
                    for breed in breeds:
                        reorderedDict.update({breed: breeds[breed]})
                    outputDict[slot][rarity][gene] = reorderedDict



# trims whitespace, removes "selected" tag before further processing
cleanUpInputFile("raw-data/prims-html.txt")
cleanUpInputFile("raw-data/secs-html.txt")
cleanUpInputFile("raw-data/terts-html.txt")

with open("raw-data/prims-html.txt", "r") as file:
    primsHtml = file.read().splitlines()
with open("raw-data/secs-html.txt", "r") as file:
    secsHtml = file.read().splitlines()
with open("raw-data/terts-html.txt", "r") as file:
    tertsHtml = file.read().splitlines()

addGeneIDs("primary", primsHtml)
addGeneIDs("secondary", secsHtml)
addGeneIDs("tertiary", tertsHtml)

hoistModern()  # moves modern ID to top of each gene (when applicable)

# ...oof so jank </3


jsonOutput = json.dumps(outputDict, indent=4)

with open("output.json", "w") as file:
    file.write(jsonOutput)

print("the json output has been (re)generated! (yay yippie, etc)")