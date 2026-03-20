"""
Read combined_protein.tsv, calculate the psm / length
"""
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from utilities import create_folder, search_target_files, read_df, text_color, perseus_group_info

def main():
    project_path = Path("D:/Repositories/25_07_small_protein")
    input_folder = Path("D:/Repositories/25_07_small_protein/FragPipe")
    output_folder = create_folder("analysis", project_path)

    # Combined file.
    combined = True
    if combined:
        output_folder = create_folder("Combine", output_folder)
        input_file = Path("D:/Repositories/25_07_small_protein/analysis/Combine/combined_filtered_proteins.tsv")
        target_file_list = [input_file]
    
    col_prot_id = "Protein ID"
    col_prot = "Protein"
    col_prot_len = "Protein Length"
    col_counts = ["Combined Total Peptides",
                  "Combined Spectral Count",
                  "Combined Unique Spectral Count",
                  "Combined Total Spectral Count"]
    
    col_result = ["TotalPeptides/Length",
                  "SpectralCount/Length",
                  "UniqueSpectralCount/Length",
                  "TotalSpectralCount/Length"]

    col_probability = ["Protein Probability",
                       "Top Peptide Probability"]
    
    ## Information for filtered files.
    fil_file = ["*_Limma.txt"]
    fil_col_prot_id = "Protein.ID"
    fil_col_prot = "Protein"
    
    # Toggle for calculate column divided by length.
    divide_len = False
    # Toggle for filtered proteins. (Use Protein name, not Protein ID)
    filter_result = False  #True
    # Toggle for filter protein length < 100.
    filter_prot_100 = True  #True
    # Toggle for data statistics.
    data_stat = False
    # Toggle for generate figures.
    gen_fig = True
    # List of columns to generate figure.
    col_to_gen = col_result  #col_probability
    # The 2 groups for comparing can be set at line 173.

    for file in target_file_list:
        print(text_color(f"Working on {file}", "green"))

        ## Create the folders for output.
        file = Path(file)
        if combined:
            parent_path = file.relative_to(project_path).parent
            leaf_folder = parent_path.name 
            stem_folder = parent_path.parent.name
            result_folder = output_folder
        else:
            parent_path = file.relative_to(input_folder).parent
            leaf_folder = parent_path.name 
            stem_folder = parent_path.parent.name
            # print(stem_folder, leaf_folder)
            result_folder = create_folder(stem_folder, output_folder)
            result_folder = create_folder(leaf_folder, result_folder)
        # print(parent_path)
        # print(result_folder)


        ## Read data.
        df = read_df(file)
        print(df)

        if divide_len:
            ## Get column location of the last "info".
            col_info_last = df.columns.get_loc(col_counts[-1])
            # print(col_info_last)

            ## Insert New columns for result.
            for i, name in enumerate(col_result, start=1):
                # print(i, name)
                df.insert(col_info_last+i, name, "")
            print(df.shape)

            ## Calculate and write to DataFrame.
            for i, col in enumerate(col_counts):
                df.loc[:, col_result[i]] = df[col] / df[col_prot_len]
            # Write to file.
            df.to_csv(result_folder / f"{leaf_folder}_{file.name}", sep="\t", index=None)
        
        if filter_result:
            # Find filtered files.
            fil_file_list = search_target_files(fil_file, file.parent)
            print(fil_file_list)
            # Read 1 file to get the protein list.
            df_fil = read_df(fil_file_list[0])
            # print(df_fil)
            fil_group, df_fil = perseus_group_info(df_fil)
            # print(df_fil)
            list_fil_prot = df_fil[fil_col_prot]
            # print(len(list_fil_prot))
            filtered_df = df[df[col_prot].isin(list_fil_prot)]
            # print(filtered_df)
            filtered_df.to_csv(result_folder / f"{leaf_folder}_filtered_{file.name}", sep="\t", index=None)

        ## Split based on protein id, proteins starts with "NC_"
        df_nc = df[df[col_prot_id].str.startswith('NC_', na=False)].copy()
        df_uni = df[~df[col_prot_id].str.startswith('NC_', na=False)].copy()
        print(f"Shape of df_nc:  {df_nc.shape}")
        print(f"Shape of df_uni: {df_uni.shape}")
        # Write to file.
        df_nc.to_csv(result_folder / f"{leaf_folder}_nc.txt", sep="\t", index=None)
        df_uni.to_csv(result_folder / f"{leaf_folder}_uni.txt", sep="\t", index=None)

        # Filter protein length < 100.
        if filter_prot_100:
            df_uni100 = df_uni[df_uni[col_prot_len] < 100].copy()
            print(f"Shape of df_uni100: {df_uni100.shape}")
            # Write to file.
            df_uni100.to_csv(result_folder / f"{leaf_folder}_uni100.txt", sep="\t", index=None)


        ## Data statistics.
        if data_stat:
            # The ratio of unique spectra for NC, uni, and uni-small
            col_unique = "Combined Unique Spectral Count"
            nc_zero = (df_nc[col_unique] == 0).sum()
            nc_unique = (df_nc[col_unique] != 0).sum()
            print(f"The non-unique and unique count for NC: "
                  f"{text_color(f'{nc_zero} / {nc_unique}', 'blue')}")

            uni_zero = (df_uni[col_unique] == 0).sum()
            uni_unique = (df_uni[col_unique] != 0).sum()
            print(f"The non-unique and unique count for UniProt: "
                  f"{text_color(f'{uni_zero} / {uni_unique}', 'blue')}")
            
            if filter_prot_100:
                uni100_zero = (df_uni100[col_unique] == 0).sum()
                uni100_unique = (df_uni100[col_unique] != 0).sum()
                print(f"The non-unique and unique count for UniProt100: "
                      f"{text_color(f'{uni100_zero} / {uni100_unique}', 'blue')}")

            # Write to file.
            with open(result_folder / f"{leaf_folder}_unique_stat.txt", "w") as stat_file:
                stat_file.write(f"## Unique spectra count for {leaf_folder} \n")
                stat_file.write(f"{'##':<23}[{'Non-unique':^12}/{'Unique':^8}] \n")
                stat_file.write(f"{'NC small protein:':<23}[{nc_zero:^12}/{nc_unique:^8}] \n")
                stat_file.write(f"{'UniProt all protein:':<23}[{uni_zero:^12}/{uni_unique:^8}] \n")
                if filter_prot_100:
                    stat_file.write(f"{'UniProt small protein:':<23}[{uni100_zero:^12}/{uni100_unique:^8}] \n")


        ## Generate figures.
        if gen_fig:
            for col in col_to_gen:
                print(f"working on {text_color(leaf_folder, 'cyan')}, "
                      f"column: {text_color(col, 'yellow')}")
                nc = pd.to_numeric(df_nc[col])
                uni = pd.to_numeric(df_uni[col])
                if filter_prot_100:
                    uni100 = pd.to_numeric(df_uni100[col])

                # Groups to compre. options: nc, uni, uni100
                groups = [nc, uni]
                groups_str = ["nc", "uni"]

                ## Statistics.
                # # center='median' is recommended for skewed distributions (common in proteomics)
                # stat, p_val = stats.levene(groups[0], groups[1], center='median')
                # print(f"Levene's p-value: {p_val:.5f}")

                # if p_val < 0.05:
                #     print("Variances are significantly different (Use Welch's T-test)")
                # else:
                #     print("Variances are equal (Use Student's T-test)")

                # # Perform t-test.
                # t_stat, p_val = stats.ttest_ind(groups[0], groups[1])

                # if p_val < 0.01:
                #     p_val = f"{p_val:.2e}"
                # else:
                #     p_val = f"{p_val:.2}"
                # print(f"t-test p-value: {p_val}")

                # Perform Mann-Whitney U Test
                u_stat, p_val = stats.mannwhitneyu(groups[0],
                                                   groups[1],
                                                   alternative='two-sided')

                print(f"U-statistic: {u_stat}")
                if p_val < 0.01:
                    p_val = f"{p_val:.2e}"
                else:
                    p_val = f"{p_val:.2}"
                print(f"U-test p-value: {p_val}")

                # Histogram distribution.
                n_bins = 20
                fig, axs = plt.subplots(1, 2, tight_layout=True)  # sharey=True,

                # We can set the number of bins with the *bins* keyword argument.
                axs[0].hist(groups[0]) #, bins=n_bins)
                axs[1].hist(groups[1]) #, bins=n_bins)

                # Annotate.
                fig.suptitle(col, fontsize=14)
                fig.supxlabel(f"p_value: {p_val}", fontstyle="italic")
                axs[0].set_title(groups_str[0])
                axs[1].set_title(groups_str[1])
                # plt.show()
                plt.savefig(result_folder / f"{col.split('/')[0]}_hist_{groups_str[0]}_{groups_str[1]}.png",
                            # dpi=300,             # High resolution for publication
                            bbox_inches='tight', # Automatically crops whitespace and ensures labels fit
                            # transparent=True,    # Great for putting plots into slides/presentations
                            facecolor='white')   # Forces background color if transparent=False

                # Box plot.
                fig, ax = plt.subplots()
                VP = ax.boxplot([groups[0], groups[1]],
                                labels=[groups_str[0], groups_str[1]]) # tick_labels after v3.9

                # Annotate.
                fig.suptitle(col, fontsize=14)
                fig.supxlabel(f"p_value: {p_val}", fontstyle="italic")

                # ax.set(xlim=(0, 8), xticks=np.arange(1, 8),
                #        ylim=(0, 8), yticks=np.arange(1, 8))

                # plt.show()
                plt.savefig(result_folder / f"{col.split('/')[0]}_box_{groups_str[0]}_{groups_str[1]}.png",
                            # dpi=300,             # High resolution for publication
                            bbox_inches='tight', # Automatically crops whitespace and ensures labels fit
                            # transparent=True,    # Great for putting plots into slides/presentations
                            facecolor='white')   # Forces background color if transparent=False


if __name__=="__main__": 
    main()