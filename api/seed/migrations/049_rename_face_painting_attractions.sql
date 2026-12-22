PRAGMA foreign_keys = OFF;

UPDATE AttractionStatus
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Front Gates'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Front Gates';

UPDATE AttractionStatus
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Tundra Trek'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Tundra Trek';

UPDATE AttractionStatus
SET CLOSED_MESSAGE = REPLACE( CLOSED_MESSAGE, 'Face Painting, Caricatures and Henna!', 'Face Painting, Body Art, and Henna!' )
WHERE ATTRACTION LIKE 'Face Painting, Body Art, and Henna! - %';

UPDATE AttractionOpeningSchedule
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Front Gates'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Front Gates';

UPDATE AttractionOpeningSchedule
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Tundra Trek'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Tundra Trek';

UPDATE AttractionOpeningSchedule
SET SCHEDULE_MESSAGE = REPLACE( SCHEDULE_MESSAGE, 'Face Painting, Caricatures and Henna!', 'Face Painting, Body Art, and Henna!' )
WHERE ATTRACTION LIKE 'Face Painting, Body Art, and Henna! - %';

UPDATE AttractionHoursSchedule
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Front Gates'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Front Gates';

UPDATE AttractionHoursSchedule
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Tundra Trek'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Tundra Trek';

UPDATE AttractionScheduleOverride
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Front Gates'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Front Gates';

UPDATE AttractionScheduleOverride
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Tundra Trek'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Tundra Trek';

UPDATE AttractionScheduleOverride
SET OVERRIDE_MESSAGE = REPLACE( OVERRIDE_MESSAGE, 'Face Painting, Caricatures and Henna!', 'Face Painting, Body Art, and Henna!' )
WHERE ATTRACTION LIKE 'Face Painting, Body Art, and Henna! - %';

UPDATE AttractionDaySeasonalAvailabilityMultiplier
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Front Gates'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Front Gates';

UPDATE AttractionDaySeasonalAvailabilityMultiplier
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Tundra Trek'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Tundra Trek';

UPDATE AttractionAnimal
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Front Gates'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Front Gates';

UPDATE AttractionAnimal
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Tundra Trek'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Tundra Trek';

UPDATE ItineraryAttraction
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Front Gates'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Front Gates';

UPDATE ItineraryAttraction
SET ATTRACTION = 'Face Painting, Body Art, and Henna! - Tundra Trek'
WHERE ATTRACTION = 'Face Painting, Caricatures and Henna! - Tundra Trek';
