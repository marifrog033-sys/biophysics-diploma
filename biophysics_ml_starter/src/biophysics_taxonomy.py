
TAXONOMY = {
    "A1": {
        "name_ru": "Молекулярная и клеточная биофизика",
        "name_en": "Molecular and cellular biophysics",
        "description_en": (
            "Physical mechanisms and properties of biological molecules "
            "and cellular systems, including protein structure and dynamics, "
            "molecular interactions, biological membranes, lipid bilayers, "
            "ion channels, membrane transport, and molecular organization "
            "of living cells."
        ),
        "criteria": (
            "The physical properties or mechanisms of molecules and cells "
            "are the main subject of research."
        ),
    },
    "A2": {
        "name_ru": "Биомеханика и механобиология",
        "name_en": "Biomechanics and mechanobiology",
        "description_en": (
            "Mechanical properties and physical behavior of biological "
            "structures, including tissues, cells, bones, blood vessels, "
            "and biomolecules. Research includes tissue mechanics, "
            "mechanotransduction, cellular forces, biomechanics, "
            "and mechanical regulation of biological processes."
        ),
        "criteria": (
            "Mechanical properties, forces, deformation, or mechanical "
            "signaling in biological systems are central research objects."
        ),
    },
    "A3": {
        "name_ru": "Биофизика биоэлектрических процессов",
        "name_en": "Biophysics of bioelectrical processes",
        "description_en": (
            "Physical and electrical mechanisms of biological activity, "
            "including membrane potentials, ion currents, action potentials, "
            "electrophysiology, neural electrical activity, bioelectric "
            "signaling, and electrical properties of excitable cells "
            "and tissues."
        ),
        "criteria": (
            "Electrical properties and physical mechanisms of biological "
            "systems are studied, rather than only clinical electrical "
            "measurements."
        ),
    },
    "A4": {
        "name_ru": "Оптическая и спектроскопическая биофизика",
        "name_en": "Optical and spectroscopic biophysics",
        "description_en": (
            "Physical interactions of light and electromagnetic radiation "
            "with biological molecules, cells, and tissues. Research includes "
            "fluorescence, phosphorescence, optical spectroscopy, "
            "photophysics, laser-tissue interactions, optical properties "
            "of biological media, and molecular imaging mechanisms."
        ),
        "criteria": (
            "Optical or spectroscopic physical mechanisms and properties "
            "of biological systems are the main subject of research."
        ),
    },
    "A5": {
        "name_ru": "Радиационная биофизика",
        "name_en": "Radiation biophysics",
        "description_en": (
            "Physical mechanisms of interaction between ionizing or "
            "non-ionizing radiation and biological systems, including "
            "energy deposition, radiation-induced molecular damage, "
            "radiation effects on cells and tissues, radiation response, "
            "and physical mechanisms of radiation-induced biological effects."
        ),
        "criteria": (
            "The interaction of radiation with biological matter or its "
            "physical mechanisms is the main research subject, not merely "
            "the clinical use of radiotherapy."
        ),
    },
    "A6": {
        "name_ru": "Вычислительная и теоретическая биофизика",
        "name_en": "Computational and theoretical biophysics",
        "description_en": (
            "Theoretical and computational investigation of physical "
            "processes in biological systems, including molecular dynamics, "
            "statistical mechanics, physical modeling of biomolecules, "
            "mathematical models of cellular processes, and simulations "
            "of biological physical phenomena."
        ),
        "criteria": (
            "Computational or mathematical methods are used to investigate "
            "physical mechanisms of biological systems, rather than only "
            "to classify biomedical data."
        ),
    },
    "B1": {
        "name_ru": "Медицинская физика и визуализация",
        "name_en": "Medical physics and biomedical imaging",
        "description_en": (
            "Physical principles and applications of medical imaging "
            "and diagnostic technologies, including magnetic resonance "
            "imaging, computed tomography, ultrasound, positron emission "
            "tomography, medical radiation physics, dosimetry, and "
            "physical methods of medical image acquisition."
        ),
        "criteria": (
            "Physical methods are primarily used for medical diagnosis, "
            "imaging, treatment, or measurement rather than being the "
            "main object of fundamental physical research."
        ),
    },
    "B2": {
        "name_ru": "Биосенсоры и биофизические измерения",
        "name_en": "Biosensors and biophysical measurement",
        "description_en": (
            "Physical sensing and measurement technologies for biological "
            "and medical applications, including optical, electrical, "
            "electrochemical, mechanical, and other biosensors, "
            "biosensing platforms, diagnostic detection systems, "
            "and biophysical measurement techniques."
        ),
        "criteria": (
            "The research focuses on the development or application "
            "of physical sensing and measurement systems for biological "
            "or medical purposes."
        ),
    },
    "B3": {
        "name_ru": "Биоматериалы и биоинженерия",
        "name_en": "Biomaterials and bioengineering",
        "description_en": (
            "Physical properties and engineering of materials interacting "
            "with biological systems, including biomaterials, hydrogels, "
            "implants, tissue engineering scaffolds, biocompatible materials, "
            "and physical characterization of engineered biological "
            "structures."
        ),
        "criteria": (
            "The research concerns engineered materials or structures "
            "for biological or medical applications, with a relevant "
            "physical component."
        ),
    },
}

DOMAIN_CLASSES = {
    "Core": "Основная медицинская биофизика",
    "Related": "Смежные направления",
    "Not": "Не относится к медицинской биофизике",
    "Uncertain": "Недостаточно информации для классификации",
}

CORE_DIRECTIONS = ["A1", "A2", "A3", "A4", "A5", "A6"]
RELATED_DIRECTIONS = ["B1", "B2", "B3"]


# Конкретные семантические эталоны для каждого направления.
# Используются для поиска тематик-кандидатов, а не для окончательной классификации.

ANCHORS = {
    "A1": [
        "Molecular biophysics studies physical properties and behavior of biological molecules, including proteins, nucleic acids and lipids.",
        "Protein folding, conformational changes and molecular dynamics in biological systems.",
        "Molecular interactions, binding kinetics and thermodynamics of protein-ligand complexes.",
        "Physical properties, organization and dynamics of biological membranes and lipid bilayers.",
        "Molecular mechanisms of ion channel gating and transport across biological membranes.",
        "Structure-function relationships and physical mechanisms of biomolecular systems.",
    ],

    "A2": [
        "Biomechanics studies mechanical properties, forces, motion and deformation in biological systems.",
        "Mechanical properties and viscoelastic behavior of cells and biological tissues.",
        "Cell mechanobiology, mechanotransduction and cellular responses to mechanical forces.",
        "Biomechanics of blood vessels, arterial walls and cardiovascular tissues.",
        "Mechanical interactions between cells and the extracellular matrix.",
        "Biophysical modeling of tissue mechanics, elasticity and deformation.",
    ],

    "A3": [
        "Biophysics of bioelectrical processes studies electrical phenomena in cells and biological tissues.",
        "Electrophysiology of neurons, excitable cells and biological membranes.",
        "Generation and propagation of action potentials in neurons and cardiac cells.",
        "Ion channel currents, membrane potential dynamics and electrical signaling.",
        "Electrical activity of the heart and biophysical mechanisms of cardiac conduction.",
        "Neural oscillations and electrical signaling in biological neural networks.",
    ],

    "A4": [
        "Optical biophysics studies interactions of light with biological molecules, cells and tissues.",
        "Fluorescence spectroscopy and fluorescence dynamics in biological systems.",
        "Optical properties of cells and tissues, including light absorption, scattering and emission.",
        "Raman spectroscopy and vibrational analysis of biological molecules.",
        "Fluorescence microscopy for studying molecular dynamics and cellular processes.",
        "Spectroscopic investigation of protein structure, conformational changes and interactions.",
    ],

    "A5": [
        "Radiation biophysics studies interactions of ionizing and non-ionizing radiation with biological systems.",
        "Physical mechanisms of radiation-induced damage to DNA, cells and biological tissues.",
        "Radiation effects on cellular structures, molecular targets and biological processes.",
        "Radiobiological mechanisms of radiation response and tissue damage.",
        "Physical principles of radiation therapy and interactions between radiation and tissue.",
        "Biophysical mechanisms of cellular response to ultraviolet and ionizing radiation.",
    ],

    "A6": [
        "Theoretical and computational biophysics uses mathematical and computational models to study biological systems.",
        "Molecular dynamics simulations of proteins, nucleic acids and biological membranes.",
        "Computational modeling of physical processes in cells and biomolecular systems.",
        "Statistical mechanics and thermodynamic modeling of biological molecules.",
        "Mathematical models of biological systems based on physical principles.",
        "Multiscale computational simulations connecting molecular, cellular and tissue-level processes.",
    ],

    "B1": [
        "Medical physics applies physical principles to medical imaging, diagnosis and treatment.",
        "Physical principles and image formation in magnetic resonance imaging.",
        "X-ray imaging, computed tomography and physical interactions of radiation with tissues.",
        "Ultrasound imaging and physical principles of acoustic wave propagation in biological tissues.",
        "Image reconstruction and quantitative analysis in biomedical imaging.",
        "Physics of medical imaging systems and optimization of diagnostic image quality.",
    ],

    "B2": [
        "Biosensors use physical and physicochemical principles to detect biological molecules and processes.",
        "Development of optical biosensors for detection of proteins, nucleic acids and biomarkers.",
        "Electrochemical biosensors and physical transduction of biological signals.",
        "Piezoelectric, acoustic and quartz crystal sensors for biomolecular detection.",
        "Physical principles of biosensing, signal transduction and biophysical measurement.",
        "Development of instruments and methods for quantitative measurement of biological parameters.",
    ],

    "B3": [
        "Biomaterials and bioengineering use engineered materials and physical principles in biomedical applications.",
        "Physical and mechanical properties of biomaterials used in tissue engineering.",
        "Biocompatible materials, hydrogels and scaffolds for tissue regeneration.",
        "Mechanical and structural characterization of artificial tissues and biomedical materials.",
        "Design and physical characterization of materials for implants and medical devices.",
        "Bioengineering approaches involving material properties and interactions with biological tissues.",
    ],
}
