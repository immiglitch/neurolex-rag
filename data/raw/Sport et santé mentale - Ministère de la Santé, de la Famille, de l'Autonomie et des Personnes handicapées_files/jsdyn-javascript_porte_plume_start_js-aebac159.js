/* #PRODUIRE{fond=javascript/porte_plume_start.js,hash=c61454c41e09776b4922204e4cb8e1fc,inserer_auto_name_texte=1,lang=fr}
   md5:beeb1d51b27a3fb8e66db91cf09db87e */


barre_outils_edition = {
    "nameSpace": "edition",
    "previewAutoRefresh": false,
    "onEnter": {
        "keepDefault": false,
        "selectionType": "return",
        "replaceWith": "\n"
    },
    "onShiftEnter": {
        "keepDefault": false,
        "replaceWith": "\n_ "
    },
    "onCtrlEnter": {
        "keepDefault": false,
        "replaceWith": "\n\n"
    },
    "markupSet": [
        {
            "name": "Transformer en {{{intertitre}}}",
            "key": "H",
            "className": "outil_header1",
            "openWith": "\n{{{",
            "closeWith": "}}}\n",
            "selectionType": "line",
            "dropMenu": [
                {
                    "id": "intertitre",
                    "name": "Transformer en {{{intertitre}}}",
                    "className": "outil_intertitre1",
                    "openWith": "\n{{{",
                    "closeWith": "}}}\n",
                    "display": true,
                    "selectionType": "line"
                },
                {
                    "id": "intertitre2",
                    "name": "Transformer en {{{**intertitre niveau deux}}}",
                    "className": "outil_intertitre2",
                    "openWith": "\n{{{**",
                    "closeWith": "}}}\n",
                    "display": true,
                    "selectionType": "line"
                },
                {
                    "id": "intertitre3",
                    "name": "Transformer en {{{***intertitre niveau trois}}}",
                    "className": "outil_intertitre3",
                    "openWith": "\n{{{***",
                    "closeWith": "}}}\n",
                    "display": true,
                    "selectionType": "line"
                },
                {
                    "id": "alignerdroite",
                    "name": "[\/Aligne \u00e0 droite\/] le paragraphe",
                    "className": "outil_alignerdroite",
                    "openWith": "\n[\/",
                    "closeWith": "\/]\n",
                    "display": true,
                    "selectionType": "line"
                },
                {
                    "id": "alignergauche",
                    "name": "[!Aligne \u00e0 gauche\u00a0!] le paragraphe",
                    "className": "outil_alignergauche",
                    "openWith": "\n[!",
                    "closeWith": "!]\n",
                    "display": true,
                    "lang": [
                        "ar",
                        "fa"
                    ],
                    "selectionType": "line"
                },
                {
                    "id": "cadretexte",
                    "name": "[(Encadrer)] le paragraphe",
                    "className": "outil_cadretexte",
                    "openWith": "\n[(",
                    "closeWith": ")]\n",
                    "display": true,
                    "selectionType": "line"
                },
                {
                    "id": "barre_cadre",
                    "name": "Placer dans une <cadre>zone de saisie de texte<\/cadre>",
                    "className": "outil_barre_cadre",
                    "openWith": "\n<cadre>",
                    "closeWith": "<\/cadre>\n",
                    "display": true,
                    "selectionType": "line"
                },
                {
                    "id": "blocs_bloc",
                    "name": "Ins\u00e9rer un bloc repli\u00e9",
                    "className": "blocs_bloc",
                    "replaceWith": "\n<bloc>Un titre\n\nPlacez votre texte ici\n<\/bloc>\n",
                    "display": true
                },
                {
                    "id": "blocs_visible",
                    "name": "Ins\u00e9rer un bloc d\u00e9pli\u00e9",
                    "className": "blocs_visible",
                    "replaceWith": "\n<visible>Un titre\n\nPlacez votre texte ici\n<\/visible>\n",
                    "display": true
                }
            ]
        },
        {
            "name": "Mettre en {{gras}}",
            "key": "B",
            "className": "outil_bold",
            "replaceWith": function(h){ return espace_si_accolade(h, '{{', '}}');},
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "italic",
                    "name": "Mettre en {italique}",
                    "key": "I",
                    "className": "outil_italic",
                    "replaceWith": function(h){ return espace_si_accolade(h, '{', '}');},
                    "display": true,
                    "selectionType": "word"
                },
                {
                    "id": "petitescapitales",
                    "name": "Mettre le texte en <sc>petites capitales<\/sc>",
                    "className": "outil_petitescapitales",
                    "openWith": "<sc>",
                    "closeWith": "<\/sc>",
                    "display": true,
                    "selectionType": "word"
                },
                {
                    "id": "stroke_through_et",
                    "name": "<del>Barrer<\/del> le texte",
                    "className": "outil_stroke_through_et",
                    "openWith": "<del>",
                    "closeWith": "<\/del>",
                    "display": true,
                    "selectionType": "word"
                },
                {
                    "id": "miseenevidence",
                    "name": "Mettre le texte en [*\u00e9vidence*]",
                    "className": "outil_miseenevidence",
                    "openWith": "[*",
                    "closeWith": "*]",
                    "display": true,
                    "selectionType": "word"
                },
                {
                    "id": "miseenevidence2",
                    "name": "Mettre le texte en [**\u00e9vidence*] (2e couleur)",
                    "className": "outil_miseenevidence2",
                    "openWith": "[**",
                    "closeWith": "*]",
                    "display": true,
                    "selectionType": "word"
                },
                {
                    "id": "exposant",
                    "name": "Mettre le texte en <sup>exposant<\/sup>",
                    "className": "outil_exposant",
                    "openWith": "<sup>",
                    "closeWith": "<\/sup>",
                    "display": true,
                    "selectionType": "word"
                },
                {
                    "id": "indice",
                    "name": "Mettre le texte en <sub>indice<\/sub>",
                    "className": "outil_indice",
                    "openWith": "<sub>",
                    "closeWith": "<\/sub>",
                    "display": true,
                    "selectionType": "word"
                },
                {
                    "id": "barre_code",
                    "name": "Mettre en forme un <code>code informatique<\/code>",
                    "className": "outil_barre_code",
                    "openWith": "<code>",
                    "closeWith": "<\/code>",
                    "display": true,
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Mettre en liste",
            "className": "outil_liste_ul separateur_avant",
            "replaceWith": function(h){ return outil_liste(h, '*');},
            "selectionType": "line",
            "forceMultiline": true,
            "dropMenu": [
                {
                    "id": "liste_ol",
                    "name": "Mettre en liste num\u00e9rot\u00e9e",
                    "className": "outil_liste_ol",
                    "replaceWith": function(h){ return outil_liste(h, '#');},
                    "display": true,
                    "selectionType": "line",
                    "forceMultiline": true
                },
                {
                    "id": "desindenter",
                    "name": "D\u00e9sindenter une liste",
                    "className": "outil_desindenter",
                    "replaceWith": function(h){return outil_desindenter(h);},
                    "display": true,
                    "selectionType": "line",
                    "forceMultiline": true
                },
                {
                    "id": "indenter",
                    "name": "Indenter une liste",
                    "className": "outil_indenter",
                    "replaceWith": function(h){return outil_indenter(h);},
                    "display": true,
                    "selectionType": "line",
                    "forceMultiline": true
                }
            ]
        },
        {
            "name": "Transformer en [lien hypertexte->http:\/\/...]",
            "key": "L",
            "className": "outil_link separateur separateur_apres sepLink",
            "openWith": "[",
            "closeWith": "->[![Veuillez indiquer l\u2019adresse de votre lien (vous pouvez indiquer une adresse Internet sous la forme http:\/\/www.monsite.com, une adresse courriel, ou simplement indiquer le num\u00e9ro d\u2019un article de ce site.]!]]",
            "dropMenu": [
                {
                    "id": "notes",
                    "name": "Transformer en [[Note de bas de page]]",
                    "className": "outil_notes",
                    "openWith": "[[",
                    "closeWith": "]]",
                    "display": true,
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Ins\u00e9rer\/modifier (le s\u00e9lectionner avant) un tableau",
            "className": "outil_barre_tableau separateur_avant",
            "replaceWith": function(markitup) { zone_selection = markitup.textarea; jQuery.modalboxload('https://sante.gouv.fr/spip.php?page=typoenluminee_tableau_edit&modalbox=oui',{minWidth: '90%', minHeight: '90%', iframe: true, type: 'iframe'});},
            "selectionType": "line"
        },
        {
            "name": "<quote>Citer un message<\/quote>",
            "key": "Q",
            "className": "outil_quote separateur separateur_apres sepGuillemets",
            "openWith": "<quote>",
            "closeWith": "<\/quote>",
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "barre_poesie",
                    "name": "Mettre en forme comme une <poesie>po\u00e9sie<\/poesie>",
                    "className": "outil_barre_poesie",
                    "openWith": "\n<poesie>\n",
                    "closeWith": "\n<\/poesie>\n",
                    "display": true,
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Entourer de \u00ab\u00a0guillemets\u00a0\u00bb",
            "className": "outil_guillemets",
            "openWith": "«",
            "closeWith": "»",
            "lang": [
                "fr",
                "eo",
                "cpf",
                "ar",
                "es"
            ],
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "guillemets_simples",
                    "name": "Entourer de \u201cguillemets de second niveau\u201d",
                    "className": "outil_guillemets_simples",
                    "openWith": "“",
                    "closeWith": "”",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf",
                        "ar",
                        "es"
                    ],
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Entourer de \u00ab\u00a0guillemets\u00a0\u00bb",
            "className": "outil_guillemets_de",
            "openWith": "„",
            "closeWith": "“",
            "lang": [
                "bg",
                "de",
                "pl",
                "hr",
                "src"
            ],
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "guillemets_de_simples",
                    "name": "Entourer de \u201cguillemets de second niveau\u201d",
                    "className": "outil_guillemets_de_simples",
                    "openWith": "&sbquo;",
                    "closeWith": "‘",
                    "display": true,
                    "lang": [
                        "bg",
                        "de",
                        "pl",
                        "hr",
                        "src"
                    ],
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Entourer de \u00ab\u00a0guillemets\u00a0\u00bb",
            "className": "outil_guillemets_simples separateur_avant",
            "openWith": "“",
            "closeWith": "”",
            "lang_not": [
                "fr",
                "eo",
                "cpf",
                "ar",
                "es",
                "bg",
                "de",
                "pl",
                "hr",
                "src"
            ],
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "guillemets_autres_simples",
                    "name": "Entourer de \u201cguillemets de second niveau\u201d",
                    "className": "outil_guillemets_uniques",
                    "openWith": "‘",
                    "closeWith": "’",
                    "display": true,
                    "lang_not": [
                        "fr",
                        "eo",
                        "cpf",
                        "ar",
                        "es",
                        "bg",
                        "de",
                        "pl",
                        "hr",
                        "src"
                    ],
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Ins\u00e9rer des caract\u00e8res sp\u00e9cifiques",
            "className": "outil_caracteres separateur separateur_apres sepCaracteres separateur_avant",
            "dropMenu": [
                {
                    "id": "A_grave",
                    "name": "Ins\u00e9rer un \u00c0",
                    "className": "outil_a_maj_grave",
                    "replaceWith": "À",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf"
                    ]
                },
                {
                    "id": "E_aigu",
                    "name": "Ins\u00e9rer un \u00c9",
                    "className": "outil_e_maj_aigu",
                    "replaceWith": "É",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf"
                    ]
                },
                {
                    "id": "E_grave",
                    "name": "Ins\u00e9rer un \u00c8",
                    "className": "outil_e_maj_grave",
                    "replaceWith": "È",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf"
                    ]
                },
                {
                    "id": "aelig",
                    "name": "Ins\u00e9rer un \u00e6",
                    "className": "outil_aelig",
                    "replaceWith": "æ",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf"
                    ]
                },
                {
                    "id": "AElig",
                    "name": "Ins\u00e9rer un \u00c6",
                    "className": "outil_aelig_maj",
                    "replaceWith": "Æ",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf"
                    ]
                },
                {
                    "id": "oe",
                    "name": "Ins\u00e9rer un \u0153",
                    "className": "outil_oe",
                    "replaceWith": "œ",
                    "display": true,
                    "lang": [
                        "fr"
                    ]
                },
                {
                    "id": "OE",
                    "name": "Ins\u00e9rer un \u0152",
                    "className": "outil_oe_maj",
                    "replaceWith": "Œ",
                    "display": true,
                    "lang": [
                        "fr"
                    ]
                },
                {
                    "id": "Ccedil",
                    "name": "Ins\u00e9rer un \u00c7",
                    "className": "outil_ccedil_maj",
                    "replaceWith": "Ç",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf"
                    ]
                },
                {
                    "id": "uppercase",
                    "name": "Passer en majuscules",
                    "className": "outil_uppercase",
                    "replaceWith": function(markitup) { return markitup.selection.toUpperCase() },
                    "display": true,
                    "lang": [
                        "fr",
                        "en"
                    ]
                },
                {
                    "id": "lowercase",
                    "name": "Passer en minuscules",
                    "className": "outil_lowercase",
                    "replaceWith": function(markitup) { return markitup.selection.toLowerCase() },
                    "display": true,
                    "lang": [
                        "fr",
                        "en"
                    ]
                }
            ]
        },
        {
            "name": "Ins\u00e9rer une nouvelle FAQ",
            "className": "outil_faq separateur separateur_apres faq_sep",
            "openBlockWith": "<faq>\n",
            "closeBlockWith": "\n<\/faq>",
            "replaceWith": function(h){ return outil_faq(h, '?', true);},
            "selectionType": "line",
            "dropMenu": [
                {
                    "id": "faq_question",
                    "name": "Ins\u00e9rer une nouvelle question",
                    "replaceWith": function(h){ return outil_faq(h, '?');},
                    "className": "outil_faq_question",
                    "selectionType": "line",
                    "forceMultiline": true,
                    "display": true
                },
                {
                    "id": "faq_titre",
                    "name": "Ins\u00e9rer un titre pour la FAQ",
                    "replaceWith": function(h){ return outil_faq(h, ':Nouveau titre');},
                    "className": "outil_faq_titre",
                    "selectionType": "line",
                    "forceMultiline": true,
                    "display": true
                }
            ]
        },
        {
            "name": "TarteAuCitron",
            "className": "tac_drop",
            "replaceWith": "",
            "dropMenu": [
                {
                    "id": "vimeo",
                    "name": "vimeo",
                    "className": "tac_vimeo",
                    "openWith": "<tac_vimeo",
                    "closeWith": ">",
                    "display": true
                },
                {
                    "id": "youtube",
                    "name": "youtube",
                    "className": "tac_youtube",
                    "openWith": "<tac_youtube",
                    "closeWith": ">",
                    "display": true
                },
                {
                    "id": "dailymotion",
                    "name": "dailymotion",
                    "className": "tac_dailymotion",
                    "openWith": "<tac_dailymotion",
                    "closeWith": ">",
                    "display": true
                },
                {
                    "id": "facebook_video",
                    "name": "facebook_video",
                    "className": "tac_facebook_video",
                    "openWith": "<tac_facebook_video",
                    "closeWith": ">",
                    "display": true
                }
            ]
        }
    ]
}

 
				// remplace ou cree -* ou -** ou -# ou -##
				function outil_liste(h, c) {
					if ((s = h.selection) && (r = s.match(/^-([*#]+) (.*)$/)))	 {
						r[1] = r[1].replace(/[#*]/g, c);
						s = '-'+r[1]+' '+r[2];
					} else {
						s = '-' + c + ' '+s;
					}
					return s;
				}

				// indente des -* ou -#
				function outil_indenter(h) {
					if (s = h.selection) {
						if (s.substr(0,2)=='-*') {
							s = '-**' + s.substr(2);
						} else if (s.substr(0,2)=='-#') {
							s = '-##' + s.substr(2);
						} else {
							s = '-* ' + s;
						}
					}
					return s;
				}

				// desindente des -* ou -** ou -# ou -##
				function outil_desindenter(h){
					if (s = h.selection) {
						if (s.substr(0,3)=='-**') {
							s = '-*' + s.substr(3);
						} else if (s.substr(0,3)=='-* ') {
							s = s.substr(3);
						} else if (s.substr(0,3)=='-##') {
							s = '-#' + s.substr(3);
						} else if (s.substr(0,3)=='-# ') {
							s = s.substr(3);
						}
					}
					return s;
				}

				// ajouter un espace avant, apres un {qqc} pour ne pas que
				// gras {{}} suivi de italique {} donnent {{{}}}, mais { {{}} }
				function espace_si_accolade(h, openWith, closeWith){
					if (s = h.selection) {
						// accolade dans la selection
						if (s.charAt(0)=='{') {
							return openWith + ' ' + s + ' ' + closeWith;
						}
						// accolade avant la selection
						else if (c = h.textarea.selectionStart) {
							if (h.textarea.value.charAt(c-1) == '{') {
								return ' ' + openWith + s + closeWith + ' ';
							}
						}
					}
					return openWith + s + closeWith;
				}
				
function outil_faq(h, c,recursif) {
			if(recursif){
				// Cas de la sélection de click sur le bouton de création de faq complète
				s = h.selection;
				lines = h.selection.split(/\r?\n/);
				var lines_final = [];
				for (j = 0, n = lines.length, i = 0; i < n; i++) {
					// si une seule ligne, on se fiche de savoir qu'elle est vide,
					// c'est volontaire si on clique le bouton
					if (n == 1 || $.trim(lines[i]) !== '') {
						if(r = lines[i].match(/^([+-o]) (.*)$/)){
							r[1] = r[1].replace(/[+-o]/g, c);
							lines_final[j] = r[1]+' '+r[2];
							j++;
						} else {
							lines_final[j] = c + ' '+lines[i];
							j++;
						}
					}
				}
				return lines_final.join('\n');
			}
			// Click sur les autres boutons
			if ((s = h.selection) && (r = s.match(/^([+-o]) (.*)$/))){
				r[1] = r[1].replace(/[+-o]/g, c);
				s = r[1]+' '+r[2];
			} else {
				s = c + ' '+s;
			}
			return s;
		}


barre_outils_forum = {
    "nameSpace": "forum",
    "previewAutoRefresh": false,
    "onEnter": {
        "keepDefault": false,
        "selectionType": "return",
        "replaceWith": "\n"
    },
    "onShiftEnter": {
        "keepDefault": false,
        "replaceWith": "\n_ "
    },
    "onCtrlEnter": {
        "keepDefault": false,
        "replaceWith": "\n\n"
    },
    "markupSet": [
        {
            "name": "Mettre en {{gras}}",
            "key": "B",
            "className": "outil_bold",
            "replaceWith": function(h){ return espace_si_accolade(h, '{{', '}}');},
            "selectionType": "word"
        },
        {
            "name": "Mettre en {italique}",
            "key": "I",
            "className": "outil_italic separateur_avant",
            "replaceWith": function(h){ return espace_si_accolade(h, '{', '}');},
            "selectionType": "word"
        },
        {
            "name": "Transformer en [lien hypertexte->http:\/\/...]",
            "key": "L",
            "className": "outil_link separateur separateur_apres sepLink separateur_avant",
            "openWith": "[",
            "closeWith": "->[![Veuillez indiquer l\u2019adresse de votre lien (vous pouvez indiquer une adresse Internet sous la forme http:\/\/www.monsite.com, une adresse courriel, ou simplement indiquer le num\u00e9ro d\u2019un article de ce site.]!]]"
        },
        {
            "name": "<quote>Citer un message<\/quote>",
            "key": "Q",
            "className": "outil_quote separateur separateur_apres sepGuillemets",
            "openWith": "\n<quote>",
            "closeWith": "<\/quote>\n",
            "selectionType": "word"
        },
        {
            "name": "Entourer de \u00ab\u00a0guillemets\u00a0\u00bb",
            "className": "outil_guillemets",
            "openWith": "«",
            "closeWith": "»",
            "lang": [
                "fr",
                "eo",
                "cpf",
                "ar",
                "es"
            ],
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "guillemets_simples",
                    "name": "Entourer de \u201cguillemets de second niveau\u201d",
                    "className": "outil_guillemets_simples",
                    "openWith": "“",
                    "closeWith": "”",
                    "display": true,
                    "lang": [
                        "fr",
                        "eo",
                        "cpf",
                        "ar",
                        "es"
                    ],
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Entourer de \u00ab\u00a0guillemets\u00a0\u00bb",
            "className": "outil_guillemets_de",
            "openWith": "„",
            "closeWith": "“",
            "lang": [
                "bg",
                "de",
                "pl",
                "hr",
                "src"
            ],
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "guillemets_de_simples",
                    "name": "Entourer de \u201cguillemets de second niveau\u201d",
                    "className": "outil_guillemets_de_simples",
                    "openWith": "&sbquo;",
                    "closeWith": "‘",
                    "display": true,
                    "lang": [
                        "bg",
                        "de",
                        "pl",
                        "hr",
                        "src"
                    ],
                    "selectionType": "word"
                }
            ]
        },
        {
            "name": "Entourer de \u00ab\u00a0guillemets\u00a0\u00bb",
            "className": "outil_guillemets_simples separateur_avant",
            "openWith": "“",
            "closeWith": "”",
            "lang_not": [
                "fr",
                "eo",
                "cpf",
                "ar",
                "es",
                "bg",
                "de",
                "pl",
                "hr",
                "src"
            ],
            "selectionType": "word",
            "dropMenu": [
                {
                    "id": "guillemets_autres_simples",
                    "name": "Entourer de \u201cguillemets de second niveau\u201d",
                    "className": "outil_guillemets_uniques",
                    "openWith": "‘",
                    "closeWith": "’",
                    "display": true,
                    "lang_not": [
                        "fr",
                        "eo",
                        "cpf",
                        "ar",
                        "es",
                        "bg",
                        "de",
                        "pl",
                        "hr",
                        "src"
                    ],
                    "selectionType": "word"
                }
            ]
        }
    ]
}

 
				// remplace ou cree -* ou -** ou -# ou -##
				function outil_liste(h, c) {
					if ((s = h.selection) && (r = s.match(/^-([*#]+) (.*)$/)))	 {
						r[1] = r[1].replace(/[#*]/g, c);
						s = '-'+r[1]+' '+r[2];
					} else {
						s = '-' + c + ' '+s;
					}
					return s;
				}

				// indente des -* ou -#
				function outil_indenter(h) {
					if (s = h.selection) {
						if (s.substr(0,2)=='-*') {
							s = '-**' + s.substr(2);
						} else if (s.substr(0,2)=='-#') {
							s = '-##' + s.substr(2);
						} else {
							s = '-* ' + s;
						}
					}
					return s;
				}

				// desindente des -* ou -** ou -# ou -##
				function outil_desindenter(h){
					if (s = h.selection) {
						if (s.substr(0,3)=='-**') {
							s = '-*' + s.substr(3);
						} else if (s.substr(0,3)=='-* ') {
							s = s.substr(3);
						} else if (s.substr(0,3)=='-##') {
							s = '-#' + s.substr(3);
						} else if (s.substr(0,3)=='-# ') {
							s = s.substr(3);
						}
					}
					return s;
				}

				// ajouter un espace avant, apres un {qqc} pour ne pas que
				// gras {{}} suivi de italique {} donnent {{{}}}, mais { {{}} }
				function espace_si_accolade(h, openWith, closeWith){
					if (s = h.selection) {
						// accolade dans la selection
						if (s.charAt(0)=='{') {
							return openWith + ' ' + s + ' ' + closeWith;
						}
						// accolade avant la selection
						else if (c = h.textarea.selectionStart) {
							if (h.textarea.value.charAt(c-1) == '{') {
								return ' ' + openWith + s + closeWith + ' ';
							}
						}
					}
					return openWith + s + closeWith;
				}
				

barre_outils_vide = {
    "nameSpace": "vide",
    "previewAutoRefresh": false,
    "markupSet": []
}

 


;(function($){

// 2 fonctions pour appeler le porte plume reutilisables pour d'autres plugins
// on envoie dedans la selection jquery qui doit etre effectuee
// ce qui evite des appels direct a markitup, aucazou on change de lib un jour
$.fn.barre_outils = function(nom, settings) {
	options = {
		lang:'fr'
	};
	$.extend(options, settings);

	return $(this)
		.not('.markItUpEditor, .no_barre')
		.markItUp(eval('barre_outils_' + nom), {lang:options.lang})
		.trigger('markItUpEditor.loaded')
		.parent().find('.markItUpButton a').attr('tabindex', -1) // ne pas tabuler les boutons
		.end(); 
};

$.fn.barre_previsualisation = function(settings) {
	options = {
		previewParserPath:"index.php?action=porte_plume_previsu", // ici une url relative pour prive/public
		textEditer:"Modifier",
		textVoir:"Voir"
	};
	$.extend(options, settings);

	return $(this)
		.not('.pp_previsualisation, .no_previsualisation')
		.previsu_spip(options)
		.trigger('markItUpPreview.loaded')
		.parent().find('.markItUpTabs a').attr('tabindex', -1) // ne pas tabuler les onglets
		.end();
};

$(window).on('load', function(){
	// ajoute les barres d'outils markitup
	function barrebouilles(){
		// fonction generique appliquee aux classes CSS :
		// inserer_barre_forum, inserer_barre_edition, inserer_previsualisation
		$('.formulaire_spip textarea.inserer_barre_forum').barre_outils('forum');
		$('.formulaire_spip textarea.inserer_barre_edition').barre_outils('edition');
		$('.formulaire_spip textarea.inserer_previsualisation').barre_previsualisation();

		 
		// fonction specifique aux formulaires de SPIP :
		// barre de forum
		$('textarea.textarea_forum').barre_outils('forum');
		 
		$('.formulaire_forum textarea[name=texte]').barre_outils('forum');
		// barre d'edition et onglets de previsualisation
		$('.formulaire_spip textarea[name=texte]')
			.barre_outils('edition').end()
			.barre_previsualisation();
		
	}
	barrebouilles();
	onAjaxLoad(barrebouilles);

});
})(jQuery);
