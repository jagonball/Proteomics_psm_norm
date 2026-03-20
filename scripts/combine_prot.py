"""
Combine all datasets.
"""

import pandas as pd
from pathlib import Path
from glob import glob
from utilities import create_folder, search_target_files, read_df, text_color, perseus_group_info

def main():
    project_path = Path("D:/Repositories/25_07_small_protein")
    input_folder = Path("D:/Repositories/25_07_small_protein/analysis")
    output_folder = create_folder("analysis", project_path)
    output_folder = create_folder("Combine", output_folder)
    
    ## Information for input files.
    file_list = ["*_filtered_combined_protein.tsv"]
    folder_find = input_folder / '*' / '*'
    target_file_list = search_target_files(file_list, folder_find)
    print(target_file_list)
    # Remove the duplicate file.
    target_file_list.pop(3)
    # for i, f in enumerate(target_file_list):
    #     print(i, f)

    ## Columns.
    comb_col = ["Protein", "Protein ID", "Entry Name", "Gene", 
                "Protein Length", "Organism", "Protein Existence",
                "Description", "Protein Probability", "Top Peptide Probability",
                "Combined Total Peptides", "Combined Spectral Count", 
                "Combined Unique Spectral Count", "Combined Total Spectral Count",
                "TotalPeptides/Length", "SpectralCount/Length",
                "UniqueSpectralCount/Length", "TotalSpectralCount/Length"]
    df_full = pd.DataFrame(columns=comb_col)
    # print(df_full)

    ## Read and combine the first 18 columns.
    for file in target_file_list:
        df = read_df(file, usecols=comb_col)
        df_full = pd.concat([df_full, df], ignore_index=True)
        # print(df_full)
    df_full.to_csv(output_folder / "combined_filtered_proteins.tsv", sep='\t', index=None)


if __name__=="__main__": 
    main()