# originally requested by Nevuah

import json


# this uses the same JSON file as the website, at fr-search-by-rarity/website/data/ ; that path can be changed below if needed
DATA_PATH = "../../../website/data/"


# sorts the breeds, and the genes for each breed, alphabetically
# it's a bit funky because sorted() returns a list (which loses the nesting of the dicts), so instead of sorting the main dict directly,
# I cross-reference it with the sorted list and copy the existing entries into the new dict in the provided order
def alphabetiseDict(oldDict):
    # includes modern in the new dict before going through sorting, to keep it at the top
    newDict = {"modern": {}}
    for breed in sorted(oldDict.keys()):
        sortedGenes = {}

        for gene in sorted(oldDict[breed]):
            sortedGenes.update({gene: oldDict[breed][gene]})
        
        newDict.update({breed: sortedGenes})

    return newDict


def sortByBreed(geneSlot):

    output = {}

    for contents in geneRarities[geneSlot].values():
        for gene, breeds in contents.items():

            for breed, breedId in breeds.items():
                if breed not in output:
                    # adds a new nested dict for the breed if there isn't one yet
                    output[breed] = {}
                
                output[breed].update({gene: breedId})

    return alphabetiseDict(output)


def formatOutput(slot):

    data = sortByBreed(slot)

    outputGenes = ""
    outputIds = ""

    for breed, genes in data.items():
        for gene, geneId in genes.items():

            if breed == "modern":
                outputGenes += f"{gene.title()}\n"
            else:
                outputGenes += f"{gene.title()} ({breed.title()})\n"
            
            outputIds += f"{geneId}\n"
            

    with open(f"output/{slot}-names.txt", "w") as file:
        file.write(outputGenes)

    with open(f"output/{slot}-ids.txt", "w") as file:
        file.write(outputIds)




with open(f"{DATA_PATH}gene-rarities.json", "r") as file:
    geneRarities = json.loads(file.read())


formatOutput("primary")
formatOutput("secondary")
formatOutput("tertiary")

print("lists generated, check the outputs folder!")

# I wrote this very distractedly during a car ride (not driving lol I can't drive) so it might be a bit janky in some parts, sorry